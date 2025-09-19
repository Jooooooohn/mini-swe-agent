import random
import copy
from typing import List, Tuple, Optional, Generator, Set
from enum import Enum
import time

class Difficulty(Enum):
    EASY = (30, 36)      # 30-36 empty cells
    MEDIUM = (37, 43)    # 37-43 empty cells
    HARD = (44, 50)      # 44-50 empty cells
    EXPERT = (51, 58)    # 51-58 empty cells

class SudokuValidator:
    """Handles all validation logic for Sudoku rules"""
    
    @staticmethod
    def is_valid_placement(grid: List[List[int]], row: int, col: int, num: int) -> bool:
        """Check if placing num at (row, col) violates Sudoku rules"""
        # Check row
        if num in grid[row]:
            return False
        
        # Check column
        if num in (grid[i][col] for i in range(9)):
            return False
        
        # Check 3x3 box
        box_row, box_col = 3 * (row // 3), 3 * (col // 3)
        for i in range(box_row, box_row + 3):
            for j in range(box_col, box_col + 3):
                if grid[i][j] == num:
                    return False
        
        return True
    
    @staticmethod
    def get_candidates(grid: List[List[int]], row: int, col: int) -> Set[int]:
        """Get all valid candidates for a cell"""
        if grid[row][col] != 0:
            return set()
        
        candidates = set(range(1, 10))
        
        # Remove row conflicts
        candidates -= set(grid[row])
        
        # Remove column conflicts
        candidates -= {grid[i][col] for i in range(9)}
        
        # Remove box conflicts
        box_row, box_col = 3 * (row // 3), 3 * (col // 3)
        for i in range(box_row, box_row + 3):
            for j in range(box_col, box_col + 3):
                candidates.discard(grid[i][j])
        
        return candidates
    
    @staticmethod
    def is_valid_grid(grid: List[List[int]]) -> bool:
        """Check if entire grid is valid"""
        for i in range(9):
            for j in range(9):
                if grid[i][j] != 0:
                    temp = grid[i][j]
                    grid[i][j] = 0
                    if not SudokuValidator.is_valid_placement(grid, i, j, temp):
                        grid[i][j] = temp
                        return False
                    grid[i][j] = temp
        return True

class SudokuSolver:
    """Advanced Sudoku solver with constraint propagation"""
    
    def __init__(self):
        self.validator = SudokuValidator()
    
    def solve_with_constraint_propagation(self, grid: List[List[int]]) -> bool:
        """Solve using constraint propagation + backtracking"""
        if self._propagate_constraints(grid):
            return self._solve_backtrack(grid)
        return False
    
    def _propagate_constraints(self, grid: List[List[int]]) -> bool:
        """Apply constraint propagation techniques"""
        changed = True
        while changed:
            changed = False
            
            # Naked singles: cells with only one candidate
            for i in range(9):
                for j in range(9):
                    if grid[i][j] == 0:
                        candidates = self.validator.get_candidates(grid, i, j)
                        if len(candidates) == 0:
                            return False  # Invalid state
                        elif len(candidates) == 1:
                            grid[i][j] = candidates.pop()
                            changed = True
            
            # Hidden singles: candidates that appear in only one cell in a unit
            changed |= self._find_hidden_singles(grid)
        
        return True
    
    def _find_hidden_singles(self, grid: List[List[int]]) -> bool:
        """Find hidden singles in rows, columns, and boxes"""
        changed = False
        
        # Check rows
        for row in range(9):
            changed |= self._find_hidden_singles_in_unit(
                grid, [(row, col) for col in range(9)]
            )
        
        # Check columns
        for col in range(9):
            changed |= self._find_hidden_singles_in_unit(
                grid, [(row, col) for row in range(9)]
            )
        
        # Check boxes
        for box_row in range(0, 9, 3):
            for box_col in range(0, 9, 3):
                cells = [(box_row + i, box_col + j) 
                        for i in range(3) for j in range(3)]
                changed |= self._find_hidden_singles_in_unit(grid, cells)
        
        return changed
    
    def _find_hidden_singles_in_unit(self, grid: List[List[int]], cells: List[Tuple[int, int]]) -> bool:
        """Find hidden singles within a unit (row, column, or box)"""
        changed = False
        candidate_positions = {}
        
        for row, col in cells:
            if grid[row][col] == 0:
                candidates = self.validator.get_candidates(grid, row, col)
                for candidate in candidates:
                    if candidate not in candidate_positions:
                        candidate_positions[candidate] = []
                    candidate_positions[candidate].append((row, col))
        
        # If a candidate appears in only one position, it must go there
        for candidate, positions in candidate_positions.items():
            if len(positions) == 1:
                row, col = positions[0]
                if grid[row][col] == 0:
                    grid[row][col] = candidate
                    changed = True
        
        return changed
    
    def _solve_backtrack(self, grid: List[List[int]]) -> bool:
        """Backtracking solver with MRV heuristic"""
        cell = self._choose_best_cell(grid)
        if cell is None:
            return True  # Solved
        
        row, col = cell
        candidates = self.validator.get_candidates(grid, row, col)
        
        for num in candidates:
            grid[row][col] = num
            if self._solve_backtrack(grid):
                return True
            grid[row][col] = 0
        
        return False
    
    def _choose_best_cell(self, grid: List[List[int]]) -> Optional[Tuple[int, int]]:
        """Choose cell with minimum remaining values (MRV heuristic)"""
        best_cell = None
        min_candidates = 10
        
        for i in range(9):
            for j in range(9):
                if grid[i][j] == 0:
                    candidates = len(self.validator.get_candidates(grid, i, j))
                    if candidates < min_candidates:
                        min_candidates = candidates
                        best_cell = (i, j)
                        if candidates == 1:
                            return best_cell  # Can't do better than 1
        
        return best_cell
    
    def count_solutions(self, grid: List[List[int]], max_solutions: int = 2) -> int:
        """Count solutions with early termination"""
        grid_copy = [row[:] for row in grid]
        return self._count_solutions_recursive(grid_copy, max_solutions, 0)
    
    def _count_solutions_recursive(self, grid: List[List[int]], max_solutions: int, current_count: int) -> int:
        """Recursive solution counting with early termination"""
        if current_count >= max_solutions:
            return current_count
        
        cell = self._choose_best_cell(grid)
        if cell is None:
            return current_count + 1
        
        row, col = cell
        candidates = self.validator.get_candidates(grid, row, col)
        
        for num in candidates:
            if current_count >= max_solutions:
                break
            grid[row][col] = num
            current_count = self._count_solutions_recursive(grid, max_solutions, current_count)
            grid[row][col] = 0
        
        return current_count
    
    def find_all_solutions(self, grid: List[List[int]], max_solutions: int = 100) -> Generator[List[List[int]], None, None]:
        """Generator that yields solutions as they're found"""
        grid_copy = [row[:] for row in grid]
        yield from self._generate_solutions(grid_copy, max_solutions, 0)
    
    def _generate_solutions(self, grid: List[List[int]], max_solutions: int, found_count: int) -> Generator[List[List[int]], None, None]:
        """Generate all solutions"""
        if found_count >= max_solutions:
            return
        
        cell = self._choose_best_cell(grid)
        if cell is None:
            yield [row[:] for row in grid]
            return
        
        row, col = cell
        candidates = self.validator.get_candidates(grid, row, col)
        
        for num in candidates:
            if found_count >= max_solutions:
                break
            grid[row][col] = num
            yield from self._generate_solutions(grid, max_solutions, found_count)
            grid[row][col] = 0

class SudokuGenerator:
    """Efficient Sudoku puzzle generator"""
    
    def __init__(self):
        self.solver = SudokuSolver()
        self.validator = SudokuValidator()
    
    def generate_complete_grid(self) -> List[List[int]]:
        """Generate a complete valid Sudoku grid efficiently"""
        grid = [[0] * 9 for _ in range(9)]
        
        # Fill diagonal boxes first (they don't interfere with each other)
        for box in range(0, 9, 3):
            self._fill_box(grid, box, box)
        
        # Fill remaining cells
        self.solver._solve_backtrack(grid)
        return grid
    
    def _fill_box(self, grid: List[List[int]], row: int, col: int) -> None:
        """Fill a 3x3 box with random valid numbers"""
        numbers = list(range(1, 10))
        random.shuffle(numbers)
        
        for i in range(3):
            for j in range(3):
                grid[row + i][col + j] = numbers[i * 3 + j]
    
    def generate_puzzle(self, difficulty: Difficulty) -> List[List[int]]:
        """Generate a puzzle with specified difficulty"""
        complete_grid = self.generate_complete_grid()
        return self._create_puzzle(complete_grid, difficulty)
    
    def _create_puzzle(self, complete_grid: List[List[int]], difficulty: Difficulty) -> List[List[int]]:
        """Create puzzle by strategically removing numbers"""
        puzzle = [row[:] for row in complete_grid]
        min_empty, max_empty = difficulty.value
        
        # Get all positions, prioritizing symmetric pairs
        positions = self._get_removal_order()
        
        removed_count = 0
        max_attempts = len(positions)
        
        for i, (row, col) in enumerate(positions):
            if removed_count >= max_empty:
                break
            
            if puzzle[row][col] == 0:
                continue
            
            # Try removing this cell
            original_value = puzzle[row][col]
            puzzle[row][col] = 0
            
            # Check if puzzle still has unique solution
            solution_count = self.solver.count_solutions(puzzle, 2)
            
            if solution_count == 1:
                removed_count += 1
            else:
                # Restore if it creates multiple solutions
                puzzle[row][col] = original_value
            
            # Early exit if we have enough empty cells and reached minimum
            if removed_count >= min_empty and i > max_attempts // 2:
                break
        
        return puzzle
    
    def _get_removal_order(self) -> List[Tuple[int, int]]:
        """Get strategic order for cell removal"""
        # Start from center and corners, work outward
        positions = []
        
        # Add center cells first
        center_cells = [(4, 4), (3, 4), (5, 4), (4, 3), (4, 5)]
        positions.extend(center_cells)
        
        # Add remaining cells in random order
        all_positions = [(i, j) for i in range(9) for j in range(9)]
        remaining = [pos for pos in all_positions if pos not in center_cells]
        random.shuffle(remaining)
        positions.extend(remaining)
        
        return positions

class SudokuPrinter:
    """Handles all display formatting"""
    
    @staticmethod
    def print_grid(grid: List[List[int]], title: str = "Sudoku Grid") -> None:
        """Print a beautifully formatted Sudoku grid"""
        print(f"\n{title}")
        print("╔═══════╤═══════╤═══════╗")
        
        for i in range(9):
            if i == 3 or i == 6:
                print("╠═══════╪═══════╪═══════╣")
            
            row = "║ "
            for j in range(9):
                if j == 3 or j == 6:
                    row += "│ "
                
                if grid[i][j] == 0:
                    row += "· "
                else:
                    row += str(grid[i][j]) + " "
            row += "║"
            print(row)
        
        print("╚═══════╧═══════╧═══════╝")

class EnhancedSudokuGame:
    """Main game class with all improvements"""
    
    def __init__(self):
        self.generator = SudokuGenerator()
        self.solver = SudokuSolver()
        self.printer = SudokuPrinter()
        self.validator = SudokuValidator()
    
    def create_and_solve_puzzle(self, difficulty: Difficulty = Difficulty.HARD, max_solutions: int = 10) -> Tuple[List[List[int]], List[List[List[int]]]]:
        """Create a puzzle and find all solutions"""
        print(f"🎯 Generating {difficulty.name} Sudoku puzzle...")
        start_time = time.time()
        
        # Generate puzzle
        puzzle = self.generator.generate_puzzle(difficulty)
        generation_time = time.time() - start_time
        
        # Print initial puzzle
        empty_cells = sum(row.count(0) for row in puzzle)
        self.printer.print_grid(puzzle, f"Initial {difficulty.name} Puzzle ({empty_cells} empty cells)")
        
        print(f"⏱️  Generation time: {generation_time:.3f} seconds")
        print(f"🔍 Finding all solutions (max {max_solutions})...")
        
        # Find solutions
        start_time = time.time()
        solutions = list(self.solver.find_all_solutions(puzzle, max_solutions))
        solve_time = time.time() - start_time
        
        print(f"✅ Found {len(solutions)} solution(s)")
        print(f"⏱️  Solve time: {solve_time:.3f} seconds")
        
        # Print solutions
        for i, solution in enumerate(solutions, 1):
            if len(solutions) == 1:
                self.printer.print_grid(solution, "Unique Solution")
            else:
                self.printer.print_grid(solution, f"Solution #{i}")
        
        # Print statistics
        self._print_statistics(puzzle, solutions, generation_time, solve_time)
        
        return puzzle, solutions
    
    def _print_statistics(self, puzzle: List[List[int]], solutions: List[List[List[int]]], 
                         gen_time: float, solve_time: float) -> None:
        """Print detailed puzzle statistics"""
        empty_cells = sum(row.count(0) for row in puzzle)
        filled_cells = 81 - empty_cells
        
        print("\n📊 Detailed Statistics:")
        print("═" * 30)
        print(f"   • Grid size: 9×9 (81 cells)")
        print(f"   • Empty cells: {empty_cells}")
        print(f"   • Filled cells: {filled_cells}")
        print(f"   • Fill ratio: {filled_cells/81:.1%}")
        print(f"   • Total solutions: {len(solutions)}")
        print(f"   • Puzzle type: {'Well-formed' if len(solutions) == 1 else 'Multiple solutions'}")
        print(f"   • Generation time: {gen_time:.3f}s")
        print(f"   • Solving time: {solve_time:.3f}s")
        
        if solutions:
            print(f"   • Valid solution: ✅ {self.validator.is_valid_grid(solutions[0])}")

def main():
    """Run the enhanced Sudoku game"""
    game = EnhancedSudokuGame()
    
    print("🎮 Enhanced Sudoku Game")
    print("=" * 40)
    
    # You can change difficulty here
    difficulties = [Difficulty.EASY, Difficulty.MEDIUM, Difficulty.HARD, Difficulty.EXPERT]
    
    for difficulty in [Difficulty.HARD]:  # Focus on HARD for this demo
        try:
            puzzle, solutions = game.create_and_solve_puzzle(difficulty, max_solutions=5)
        except Exception as e:
            print(f"❌ Error: {e}")
            continue
        
        print("\n" + "="*50)

if __name__ == "__main__":
    main()
