import random
import copy

class SudokuGame:
    def __init__(self):
        self.grid = [[0 for _ in range(9)] for _ in range(9)]
        self.solutions = []
    
    def print_grid(self, grid, title="Sudoku Grid"):
        """Print a formatted Sudoku grid"""
        print(f"\n{title}")
        print("=" * 25)
        for i in range(9):
            if i % 3 == 0 and i != 0:
                print("------+-------+------")
            row = ""
            for j in range(9):
                if j % 3 == 0 and j != 0:
                    row += "| "
                if grid[i][j] == 0:
                    row += ". "
                else:
                    row += str(grid[i][j]) + " "
            print(row)
        print()
    
    def is_valid(self, grid, row, col, num):
        """Check if placing num at (row, col) is valid"""
        # Check row
        for j in range(9):
            if grid[row][j] == num:
                return False
        
        # Check column
        for i in range(9):
            if grid[i][col] == num:
                return False
        
        # Check 3x3 box
        start_row = (row // 3) * 3
        start_col = (col // 3) * 3
        for i in range(start_row, start_row + 3):
            for j in range(start_col, start_col + 3):
                if grid[i][j] == num:
                    return False
        
        return True
    
    def generate_complete_grid(self):
        """Generate a complete valid Sudoku grid"""
        grid = [[0 for _ in range(9)] for _ in range(9)]
        
        def fill_grid(grid):
            for i in range(9):
                for j in range(9):
                    if grid[i][j] == 0:
                        numbers = list(range(1, 10))
                        random.shuffle(numbers)
                        for num in numbers:
                            if self.is_valid(grid, i, j, num):
                                grid[i][j] = num
                                if fill_grid(grid):
                                    return True
                                grid[i][j] = 0
                        return False
            return True
        
        fill_grid(grid)
        return grid
    
    def count_solutions(self, grid):
        """Count the number of solutions for a given grid"""
        def solve_count(grid, count=[0]):
            if count[0] > 1:  # Early termination if more than 1 solution
                return count[0]
            
            for i in range(9):
                for j in range(9):
                    if grid[i][j] == 0:
                        for num in range(1, 10):
                            if self.is_valid(grid, i, j, num):
                                grid[i][j] = num
                                solve_count(grid, count)
                                grid[i][j] = 0
                        return count[0]
            count[0] += 1
            return count[0]
        
        return solve_count([row[:] for row in grid])
    
    def generate_puzzle(self, difficulty_level=40):
        """
        Generate a Sudoku puzzle by removing numbers from a complete grid
        difficulty_level: number of cells to remove (higher = more difficult)
        """
        # Generate a complete grid
        complete_grid = self.generate_complete_grid()
        puzzle = [row[:] for row in complete_grid]
        
        # Get all cell positions
        positions = [(i, j) for i in range(9) for j in range(9)]
        random.shuffle(positions)
        
        removed = 0
        for row, col in positions:
            if removed >= difficulty_level:
                break
            
            # Temporarily remove the number
            backup = puzzle[row][col]
            puzzle[row][col] = 0
            
            # Check if puzzle still has unique solution
            if self.count_solutions([r[:] for r in puzzle]) == 1:
                removed += 1
            else:
                # Restore the number if it creates multiple solutions
                puzzle[row][col] = backup
        
        self.grid = puzzle
        return puzzle
    
    def find_empty_cell(self, grid):
        """Find the next empty cell in the grid"""
        for i in range(9):
            for j in range(9):
                if grid[i][j] == 0:
                    return i, j
        return None
    
    def solve_all_solutions(self, grid):
        """Find all possible solutions for the given Sudoku grid"""
        solutions = []
        
        def backtrack(grid):
            empty = self.find_empty_cell(grid)
            if empty is None:
                # Found a solution
                solutions.append([row[:] for row in grid])
                return
            
            row, col = empty
            for num in range(1, 10):
                if self.is_valid(grid, row, col, num):
                    grid[row][col] = num
                    backtrack(grid)
                    grid[row][col] = 0
        
        # Create a copy to avoid modifying the original
        grid_copy = [row[:] for row in grid]
        backtrack(grid_copy)
        return solutions
    
    def play(self):
        """Main game function"""
        print("🎯 Sudoku Game - Generating Difficult Puzzle...")
        print("Generating a puzzle with ~40-45 empty cells for difficult level...")
        
        # Generate a difficult puzzle (40-45 empty cells)
        difficulty = random.randint(40, 45)
        initial_grid = self.generate_puzzle(difficulty)
        
        # Print initial state
        empty_cells = sum(row.count(0) for row in initial_grid)
        self.print_grid(initial_grid, f"Initial Puzzle State ({empty_cells} empty cells)")
        
        print("🔍 Finding all possible solutions...")
        
        # Find all solutions
        all_solutions = self.solve_all_solutions(initial_grid)
        
        print(f"✅ Found {len(all_solutions)} solution(s)")
        
        # Print all solutions
        if len(all_solutions) == 1:
            self.print_grid(all_solutions[0], "Unique Solution")
        else:
            for i, solution in enumerate(all_solutions, 1):
                self.print_grid(solution, f"Solution #{i}")
        
        return initial_grid, all_solutions

def main():
    """Run the Sudoku game"""
    game = SudokuGame()
    initial_puzzle, solutions = game.play()
    
    # Additional statistics
    print("\n📊 Puzzle Statistics:")
    print(f"   • Empty cells: {sum(row.count(0) for row in initial_puzzle)}")
    print(f"   • Filled cells: {81 - sum(row.count(0) for row in initial_puzzle)}")
    print(f"   • Total solutions found: {len(solutions)}")
    print(f"   • Puzzle difficulty: {'Unique solution' if len(solutions) == 1 else 'Multiple solutions'}")

if __name__ == "__main__":
    main()
