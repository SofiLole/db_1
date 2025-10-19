def create_board():
    board = []
    for _ in range(10):
        row = ['.'] * 10
        board.append(row)
    return board
def print_board(board):
    for row in board:
        print(' '.join(row))
