from app import db
import json
from datetime import datetime

class CubeSolveSession(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.String(36), unique=True, nullable=False)
    face_images = db.Column(db.Text)  # JSON string of face image paths
    cube_state = db.Column(db.Text)   # JSON string of cube state
    solution = db.Column(db.Text)     # JSON string of solution moves
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    
    def get_face_images(self):
        """Get face images as dictionary"""
        if self.face_images:
            return json.loads(self.face_images)
        return {}
    
    def set_face_images(self, face_images):
        """Set face images from dictionary"""
        self.face_images = json.dumps(face_images)
    
    def get_cube_state(self):
        """Get cube state as dictionary"""
        if self.cube_state:
            return json.loads(self.cube_state)
        return {}
    
    def set_cube_state(self, cube_state):
        """Set cube state from dictionary"""
        self.cube_state = json.dumps(cube_state)
    
    def get_solution(self):
        """Get solution as list"""
        if self.solution:
            return json.loads(self.solution)
        return []
    
    def set_solution(self, solution):
        """Set solution from list"""
        self.solution = json.dumps(solution)
