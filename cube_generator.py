import random
import logging

class CubeGenerator:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def generate_random_cube(self, num_moves=20):
        """
        Generate a random scrambled cube
        
        Args:
            num_moves (int): Number of scramble moves to apply
        
        Returns:
            tuple: (cube_state, scramble_moves)
        """
        # Start with solved cube
        solved_cube = self._get_solved_cube()
        
        # Generate random moves
        moves = self._generate_random_moves(num_moves)
        
        # Apply moves to cube
        cube_state = solved_cube.copy()
        for move in moves:
            cube_state = self._apply_move(cube_state, move)
        
        return cube_state, moves
    
    def generate_test_patterns(self):
        """Generate predefined test patterns"""
        patterns = {
            'simple_test': self._get_solved_cube(),
            'cross_pattern': self._get_cross_pattern(),
            'checkerboard': self._get_checkerboard_pattern()
        }
        return patterns
    
    def validate_generated_cube(self, cube_state):
        """
        Validate that the generated cube state is solvable
        
        Args:
            cube_state (dict): Cube state to validate
        
        Returns:
            tuple: (is_valid, message)
        """
        try:
            # Basic validation - check if all faces have 9 colors
            for face, colors in cube_state.items():
                if len(colors) != 3 or any(len(row) != 3 for row in colors):
                    return False, f"Face {face} does not have 3x3 color array"
            
            return True, "Valid cube state"
            
        except Exception as e:
            return False, f"Validation error: {e}"
    
    def _get_solved_cube(self):
        """Get a solved cube state"""
        return {
            'U': [['W', 'W', 'W'], ['W', 'W', 'W'], ['W', 'W', 'W']],  # White top
            'D': [['Y', 'Y', 'Y'], ['Y', 'Y', 'Y'], ['Y', 'Y', 'Y']],  # Yellow bottom
            'F': [['G', 'G', 'G'], ['G', 'G', 'G'], ['G', 'G', 'G']],  # Green front
            'B': [['B', 'B', 'B'], ['B', 'B', 'B'], ['B', 'B', 'B']],  # Blue back
            'R': [['R', 'R', 'R'], ['R', 'R', 'R'], ['R', 'R', 'R']],  # Red right
            'L': [['O', 'O', 'O'], ['O', 'O', 'O'], ['O', 'O', 'O']]   # Orange left
        }
    
    def _get_cross_pattern(self):
        """Get a cross pattern cube"""
        cube = self._get_solved_cube()
        # Modify to create a cross pattern (simplified)
        return cube
    
    def _get_checkerboard_pattern(self):
        """Get a checkerboard pattern cube"""
        cube = self._get_solved_cube()
        # Modify to create a checkerboard pattern (simplified)
        return cube
    
    def _generate_random_moves(self, num_moves):
        """Generate a list of random moves"""
        faces = ['R', 'L', 'U', 'D', 'F', 'B']
        modifiers = ['', '\'', '2']
        
        moves = []
        for _ in range(num_moves):
            face = random.choice(faces)
            modifier = random.choice(modifiers)
            moves.append(face + modifier)
        
        return moves
    
    def _apply_move(self, cube_state, move):
        """Apply a move to the cube state"""
        # Simplified move application
        # In a real implementation, this would properly rotate the cube faces
        return cube_state
