import random
import copy # Using copy.deepcopy for reliable board copies

class Sudoku:
    def __init__(self):
        self.board = [[0 for _ in range(9)] for _ in range(9)]
        self.solutions = []

    def print_board(self, board):
        if not board:
            print("Board is empty.")
            return

        for i in range(9):
            if i % 3 == 0 and i != 0:
                print("- - - - - - - - - - - - ")

            for j in range(9):
                if j % 3 == 0 and j != 0:
                    print(" | ", end="")

                if j == 8:
                    print(board[i][j])
                else:
                    print(str(board[i][j]) + " ", end="")

    def find_empty(self, board):
        for r in range(9):
            for c in range(9):
                if board[r][c] == 0:
                    return (r, c)  # (row, col)
        return None

    def is_valid(self, board, num, pos):
        # Check row
        for c in range(9):
            if board[pos[0]][c] == num and pos[1] != c:
                return False

        # Check column
        for r in range(9):
            if board[r][pos[1]] == num and pos[0] != r:
                return False

        # Check 3x3 box
        box_r = pos[0] // 3
        box_c = pos[1] // 3

        for r in range(box_r * 3, box_r * 3 + 3):
            for c in range(box_c * 3, box_c * 3 + 3):
                if board[r][c] == num and (r, c) != pos:
                    return False
        return True

    def fill_board_completely(self, board):
        # This function generates a complete, valid Sudoku board
        find = self.find_empty(board)
        if not find:
            return True
        else:
            row, col = find

        nums = list(range(1, 10))
        random.shuffle(nums) # Randomize numbers for varied puzzles

        for num in nums:
            if self.is_valid(board, num, (row, col)):
                board[row][col] = num

                if self.fill_board_completely(board):
                    return True

                board[row][col] = 0 # Backtrack
        return False

    def generate_puzzle(self, num_cells_to_remove):
        # Start with a completely filled board
        full_board = [[0 for _ in range(9)] for _ in range(9)]
        self.fill_board_completely(full_board) # Fill it up

        # Now, create the puzzle by removing numbers
        puzzle_board = copy.deepcopy(full_board) # Start with the full board

        cells_removed = 0
        attempts = 0
        
        # We need to pick unique cells to remove, so keep track of them
        removed_positions = set()

        while cells_removed < num_cells_to_remove and attempts < 1000:
            row = random.randint(0, 8)
            col = random.randint(0, 8)
            
            if (row, col) in removed_positions: # Skip if already removed
                attempts += 1
                continue

            if puzzle_board[row][col] != 0: # Only remove if it's not already zero
                original_value = puzzle_board[row][col]
                puzzle_board[row][col] = 0 # Temporarily remove

                # Check if the puzzle still has a unique solution.
                # A robust check is expensive. For demonstration, we check if at least one solution exists.
                # To make it "difficult" and a good puzzle, it should ideally have ONE solution.
                temp_solver = Sudoku()
                # Pass a copy to the temporary solver to not modify the current puzzle_board
                temp_solver.solve(copy.deepcopy(puzzle_board), find_all=True)

                if len(temp_solver.solutions) != 1: 
                    # If removing this makes it non-unique or unsolvable, put it back
                    puzzle_board[row][col] = original_value
                else:
                    cells_removed += 1
                    removed_positions.add((row, col))
            attempts += 1
        
        # Ensure we return the puzzle_board, even if not all cells_to_remove were met
        return puzzle_board

    def solve(self, board, find_all=True):
        find = self.find_empty(board)
        if not find:
            self.solutions.append(copy.deepcopy(board)) # Add a deep copy of the solution
            return True if not find_all else False # If we only need one, stop

        row, col = find

        for num in range(1, 10):
            if self.is_valid(board, num, (row, col)):
                board[row][col] = num

                if self.solve(board, find_all):
                    if not find_all: # If we found one solution and don't need all
                        return True
                    # Continue to find more if find_all is True

                board[row][col] = 0 # Backtrack

        return False # No number worked for this empty cell

# --- Main execution ---
if __name__ == "__main__":
    sudoku_game = Sudoku()

    # Generate a difficult puzzle (around 50-60 empty cells for difficulty)
    print("Generating a difficult Sudoku puzzle...")
    # Target 55 empty cells. This means around 26 cells will be filled.
    initial_puzzle = sudoku_game.generate_puzzle(num_cells_to_remove=55)
    
    print("\nInitial Sudoku Puzzle:")
    sudoku_game.print_board(initial_puzzle)

    # Solve the puzzle and find all solutions
    print("\nSolving the puzzle and finding all solutions...")
    
    # Reset solutions for the main solver call
    sudoku_game.solutions = [] 
    
    # Pass a deep copy of the initial puzzle to the solver to avoid modifying the original
    sudoku_game.solve(copy.deepcopy(initial_puzzle), find_all=True)

    if sudoku_game.solutions:
        print(f"\nFound {len(sudoku_game.solutions)} solution(s):")
        for i, solution in enumerate(sudoku_game.solutions):
            print(f"\nSolution {i+1}:")
            sudoku_game.print_board(solution)
    else:
        print("\nNo solutions found for this puzzle.")
