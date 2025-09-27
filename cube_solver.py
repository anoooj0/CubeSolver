import kociemba
import logging

class CubeSolver:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def solve_cube(self, cube_state):
        """
        Solve a Rubik's cube given its state
        
        Args:
            cube_state (dict): Dictionary with face codes as keys and color arrays as values
                              Format: {'U': [colors], 'D': [colors], 'F': [colors], 
                                     'B': [colors], 'R': [colors], 'L': [colors]}
        
        Returns:
            tuple: (success, result) where success is bool and result is solution or error message
        """
        try:
            # Convert cube state to kociemba format
            cube_string = self._convert_to_kociemba_format(cube_state)
            
            # Solve using kociemba
            solution = kociemba.solve(cube_string)
            
            # Convert solution to list of moves
            moves = solution.split() if solution else []
            
            return True, moves
            
        except Exception as e:
            self.logger.error(f"Error solving cube: {e}")
            return False, str(e)
    
    def _convert_to_kociemba_format(self, cube_state):
        """
        Convert cube state to kociemba string format
        
        Kociemba expects: UUUUUUUUURRRRRRRRRFFFFFFFFFDDDDDDDDDLLLLLLLLLBBBBBBBBB
        Where each letter represents a color: U, R, F, D, L, B
        """
        # Map face codes to positions in kociemba string
        face_order = ['U', 'R', 'F', 'D', 'L', 'B']
        
        # Color mapping - map actual colors to face positions
        color_map = {
            'W': 'U',  # White -> U (Up)
            'R': 'R',  # Red -> R (Right)
            'B': 'B',  # Blue -> B (Back)
            'O': 'L',  # Orange -> L (Left)
            'G': 'F',  # Green -> F (Front)
            'Y': 'D'   # Yellow -> D (Down)
        }
        
        kociemba_string = ""
        
        for face in face_order:
            if face in cube_state:
                # Convert 3x3 face to string (row by row)
                face_colors = cube_state[face]
                for row in face_colors:
                    for color in row:
                        mapped_color = color_map.get(color, face)  # Default to face letter
                        kociemba_string += mapped_color
            else:
                # Fill with face letter if face missing
                kociemba_string += face * 9
        
        return kociemba_string
    
    def get_move_description(self, move):
        """Get human-readable description of a move"""
        descriptions = {
            'R': 'Right face clockwise 90°',
            'R\'': 'Right face counterclockwise 90°',
            'R2': 'Right face 180°',
            'L': 'Left face clockwise 90°',
            'L\'': 'Left face counterclockwise 90°',
            'L2': 'Left face 180°',
            'U': 'Upper face clockwise 90°',
            'U\'': 'Upper face counterclockwise 90°',
            'U2': 'Upper face 180°',
            'D': 'Down face clockwise 90°',
            'D\'': 'Down face counterclockwise 90°',
            'D2': 'Down face 180°',
            'F': 'Front face clockwise 90°',
            'F\'': 'Front face counterclockwise 90°',
            'F2': 'Front face 180°',
            'B': 'Back face clockwise 90°',
            'B\'': 'Back face counterclockwise 90°',
            'B2': 'Back face 180°'
        }
        return descriptions.get(move, f'Unknown move: {move}')
