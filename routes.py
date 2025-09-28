import os
import uuid
from flask import render_template, request, flash, redirect, url_for, jsonify, session
from werkzeug.utils import secure_filename
from app import app, db
from models import CubeSolveSession
from cube_solver import CubeSolver
from image_processor_simple import CubeImageProcessor
from cube_generator import CubeGenerator
import logging

# Initialize processors
cube_solver = CubeSolver()
image_processor = CubeImageProcessor()
cube_generator = CubeGenerator()

# Configure allowed file extensions
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')

@app.route('/capture')
def capture():
    """Cube face capture page"""
    # Create new session if not exists
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
        
        # Create database session
        cube_session = CubeSolveSession()
        cube_session.session_id = session['session_id']
        db.session.add(cube_session)
        db.session.commit()
    
    # Get current session from database
    cube_session = CubeSolveSession.query.filter_by(session_id=session['session_id']).first()
    if not cube_session:
        # Session not found, create new one
        session['session_id'] = str(uuid.uuid4())
        cube_session = CubeSolveSession()
        cube_session.session_id = session['session_id']
        db.session.add(cube_session)
        db.session.commit()
    
    # Get current face images
    face_images = cube_session.get_face_images()
    
    # Define face order and names
    faces = [
        ('front', 'Front (Green center)'),
        ('back', 'Back (Blue center)'), 
        ('right', 'Right (Red center)'),
        ('left', 'Left (Orange center)'),
        ('up', 'Top (White center)'),
        ('down', 'Bottom (Yellow center)')
    ]
    
    return render_template('capture.html', faces=faces, face_images=face_images)

@app.route('/upload_face', methods=['POST'])
def upload_face():
    """Handle face image upload"""
    try:
        if 'session_id' not in session:
            flash('Session expired. Please start over.', 'error')
            return redirect(url_for('capture'))
        
        face = request.form.get('face')
        if not face or 'image' not in request.files:
            flash('Please select a face and upload an image.', 'error')
            return redirect(url_for('capture'))
        
        file = request.files['image']
        if file.filename == '':
            flash('No file selected.', 'error')
            return redirect(url_for('capture'))
        
        if not allowed_file(file.filename):
            flash('Invalid file type. Please upload an image file.', 'error')
            return redirect(url_for('capture'))
        
        # Get session from database
        cube_session = CubeSolveSession.query.filter_by(session_id=session['session_id']).first()
        if not cube_session:
            flash('Session not found. Please start over.', 'error')
            return redirect(url_for('capture'))
        
        # Save uploaded file
        filename = secure_filename(f"{session['session_id']}_{face}_{file.filename}")
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Update face images in database
        face_images = cube_session.get_face_images()
        face_images[face] = filepath
        cube_session.set_face_images(face_images)
        db.session.commit()
        
        flash(f'Successfully uploaded {face} face image.', 'success')
        
        # Check if all faces are uploaded
        required_faces = ['front', 'back', 'right', 'left', 'up', 'down']
        if all(face in face_images for face in required_faces):
            return redirect(url_for('process_cube'))
        
        return redirect(url_for('capture'))
        
    except Exception as e:
        app.logger.error(f"Error uploading face image: {e}")
        flash('Error uploading image. Please try again.', 'error')
        return redirect(url_for('capture'))

@app.route('/process_cube')
def process_cube():
    """Process all uploaded images and solve the cube"""
    try:
        if 'session_id' not in session:
            flash('Session expired. Please start over.', 'error')
            return redirect(url_for('capture'))
        
        # Get session from database
        cube_session = CubeSolveSession.query.filter_by(session_id=session['session_id']).first()
        if not cube_session:
            flash('Session not found. Please start over.', 'error')
            return redirect(url_for('capture'))
        
        face_images = cube_session.get_face_images()
        required_faces = ['front', 'back', 'right', 'left', 'up', 'down']
        
        # Check if all faces are uploaded
        if not all(face in face_images for face in required_faces):
            flash('Please upload all 6 face images before processing.', 'error')
            return redirect(url_for('capture'))
        
        # Process each face image to extract colors
        app.logger.info("Processing cube face images...")
        cube_state = {}
        
        # Map face names to solver face codes
        face_mapping = {
            'up': 'U',      # White center (top)
            'down': 'D',    # Yellow center (bottom) 
            'front': 'F',   # Green center (front)
            'back': 'B',    # Blue center (back)
            'right': 'R',   # Red center (right)
            'left': 'L'     # Orange center (left)
        }
        
        for face_name, image_path in face_images.items():
            if face_name in face_mapping:
                colors = image_processor.process_cube_face(image_path)
                if colors is None:
                    flash(f'Failed to process {face_name} face image. Please retake the photo.', 'error')
                    return redirect(url_for('capture'))
                
                cube_state[face_mapping[face_name]] = colors
        
        # Save cube state to database
        cube_session.set_cube_state(cube_state)
        db.session.commit()
        
        # Solve the cube
        app.logger.info("Solving cube...")
        success, result = cube_solver.solve_cube(cube_state)
        
        if not success:
            flash(f'Error solving cube: {result}', 'error')
            return redirect(url_for('capture'))
        
        # Save solution to database
        cube_session.set_solution(result)
        cube_session.completed_at = db.func.now()
        db.session.commit()
        
        if not result:
            flash('Cube is already solved!', 'info')
        else:
            flash(f'Solution found with {len(result)} moves!', 'success')
        
        return redirect(url_for('solution'))
        
    except Exception as e:
        app.logger.error(f"Error processing cube: {e}")
        flash('Error processing cube. Please try again.', 'error')
        return redirect(url_for('capture'))

@app.route('/solution')
def solution():
    """Display cube solution"""
    try:
        if 'session_id' not in session:
            flash('Session expired. Please start over.', 'error')
            return redirect(url_for('index'))
        
        # Get session from database
        cube_session = CubeSolveSession.query.filter_by(session_id=session['session_id']).first()
        if not cube_session or not cube_session.solution:
            flash('No solution found. Please capture and process cube images first.', 'error')
            return redirect(url_for('capture'))
        
        solution_moves = cube_session.get_solution()
        cube_state = cube_session.get_cube_state()
        
        # Create move descriptions
        move_descriptions = []
        for i, move in enumerate(solution_moves):
            description = cube_solver.get_move_description(move)
            move_descriptions.append({
                'step': i + 1,
                'move': move,
                'description': description
            })
        
        return render_template('solution.html', 
                             moves=move_descriptions,
                             cube_state=cube_state,
                             total_moves=len(solution_moves))
        
    except Exception as e:
        app.logger.error(f"Error displaying solution: {e}")
        flash('Error loading solution. Please try again.', 'error')
        return redirect(url_for('index'))

@app.route('/generate_random')
def generate_random():
    """Generate a random scrambled cube and solve it"""
    try:
        # Create or get session
        if 'session_id' not in session:
            session['session_id'] = str(uuid.uuid4())
        
        # Get or create cube session
        cube_session = CubeSolveSession.query.filter_by(session_id=session['session_id']).first()
        if not cube_session:
            cube_session = CubeSolveSession()
            cube_session.session_id = session['session_id']
            db.session.add(cube_session)
        
        # Generate random cube
        num_moves = int(request.args.get('moves', 20))  # Default 20 scramble moves
        cube_state, scramble_moves = cube_generator.generate_random_cube(num_moves)
        
        # Validate the generated cube
        is_valid, validation_message = cube_generator.validate_generated_cube(cube_state)
        if not is_valid:
            flash(f'Generated invalid cube: {validation_message}', 'error')
            return redirect(url_for('index'))
        
        # Save cube state
        cube_session.set_cube_state(cube_state)
        db.session.commit()
        
        # Solve the cube
        app.logger.info("Solving generated random cube...")
        success, result = cube_solver.solve_cube(cube_state)
        
        if not success:
            flash(f'Error solving generated cube: {result}', 'error')
            return redirect(url_for('index'))
        
        # Save solution
        cube_session.set_solution(result)
        cube_session.completed_at = db.func.now()
        db.session.commit()
        
        flash(f'Generated random cube with {num_moves} scramble moves! Solution found with {len(result)} moves.', 'success')
        return redirect(url_for('solution'))
        
    except Exception as e:
        app.logger.error(f"Error generating random cube: {e}")
        flash('Error generating random cube. Please try again.', 'error')
        return redirect(url_for('index'))

@app.route('/test_patterns')
def test_patterns():
    """Test with predefined cube patterns"""
    try:
        # Create or get session
        if 'session_id' not in session:
            session['session_id'] = str(uuid.uuid4())
        
        # Get or create cube session
        cube_session = CubeSolveSession.query.filter_by(session_id=session['session_id']).first()
        if not cube_session:
            cube_session = CubeSolveSession()
            cube_session.session_id = session['session_id']
            db.session.add(cube_session)
        
        # Get pattern name from query parameter
        pattern_name = request.args.get('pattern', 'simple_test')
        patterns = cube_generator.generate_test_patterns()
        
        if pattern_name not in patterns:
            flash(f'Unknown test pattern: {pattern_name}', 'error')
            return redirect(url_for('index'))
        
        cube_state = patterns[pattern_name]
        
        # Save cube state
        cube_session.set_cube_state(cube_state)
        db.session.commit()
        
        # Solve the cube
        app.logger.info(f"Solving test pattern: {pattern_name}")
        success, result = cube_solver.solve_cube(cube_state)
        
        if not success:
            flash(f'Error solving test pattern: {result}', 'error')
            return redirect(url_for('index'))
        
        # Save solution
        cube_session.set_solution(result)
        cube_session.completed_at = db.func.now()
        db.session.commit()
        
        flash(f'Solved test pattern "{pattern_name}" with {len(result)} moves!', 'success')
        return redirect(url_for('solution'))
        
    except Exception as e:
        app.logger.error(f"Error with test pattern: {e}")
        flash('Error loading test pattern. Please try again.', 'error')
        return redirect(url_for('index'))

@app.route('/reset')
def reset():
    """Reset current session and start over"""
    try:
        if 'session_id' in session:
            # Clean up uploaded files
            cube_session = CubeSolveSession.query.filter_by(session_id=session['session_id']).first()
            if cube_session:
                face_images = cube_session.get_face_images()
                for image_path in face_images.values():
                    try:
                        if os.path.exists(image_path):
                            os.remove(image_path)
                    except Exception as e:
                        app.logger.warning(f"Could not remove file {image_path}: {e}")
                
                # Delete database record
                db.session.delete(cube_session)
                db.session.commit()
        
        # Clear session
        session.clear()
        flash('Session reset. You can start capturing a new cube.', 'info')
        
    except Exception as e:
        app.logger.error(f"Error resetting session: {e}")
        flash('Error resetting session.', 'error')
    
    return redirect(url_for('index'))

@app.route('/api/cube_state')
def api_cube_state():
    """API endpoint to get current cube state as JSON"""
    try:
        if 'session_id' not in session:
            return jsonify({'error': 'No session found'}), 400
        
        cube_session = CubeSolveSession.query.filter_by(session_id=session['session_id']).first()
        if not cube_session:
            return jsonify({'error': 'Session not found'}), 404
        
        cube_state = cube_session.get_cube_state()
        if not cube_state:
            return jsonify({'error': 'No cube state found'}), 404
        
        return jsonify({'cube_state': cube_state})
        
    except Exception as e:
        app.logger.error(f"Error getting cube state: {e}")
        return jsonify({'error': 'Internal server error'}), 500

# Error handlers
@app.errorhandler(404)
def not_found_error(error):
    return render_template('base.html', 
                         content='<div class="alert alert-danger">Page not found</div>'), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('base.html',
                         content='<div class="alert alert-danger">Internal server error</div>'), 500
