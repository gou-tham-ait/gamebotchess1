import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import chess
from src.chess_engine import get_ai_move

# Premium dark colors matching the entire suite
BG_DARK = "#1E1F29"
BG_PANEL = "#2B2D3A"
ACCENT_BLUE = "#38BDF8"
ACCENT_GREEN = "#34D399"
ACCENT_YELLOW = "#FBBF24"
ACCENT_RED = "#F87171"
TEXT_LIGHT = "#F1F5F9"
TEXT_MUTED = "#94A3B8"
BOARD_LIGHT = "#F0D9B5"
BOARD_DARK = "#B58863"

UNICODE_PIECES = {
    'P': '♙', 'N': '♘', 'B': '♗', 'R': '♖', 'Q': '♕', 'K': '♔',
    'p': '♟', 'n': '♞', 'b': '♝', 'r': '♜', 'q': '♛', 'k': '♚'
}

class ChessGameGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("♟️ Smart AI Chess Arena")
        self.root.geometry("1100x650")
        self.root.configure(bg=BG_DARK)
        self.root.minsize(1050, 600)

        # Game state variables
        self.chess_board = chess.Board()
        self.chess_selected_square = None
        self.chess_ai_difficulty = "Medium"
        self.chess_game_history = []
        self.chess_player_color = chess.WHITE
        self.chess_status_text = tk.StringVar(value="Your Turn (White)")

        self.setup_styles()
        self.build_ui()

    def setup_styles(self):
        self.style = ttk.Style()
        self.style.theme_use('clam')

        self.style.configure('.', background=BG_DARK, foreground=TEXT_LIGHT)
        self.style.configure('TFrame', background=BG_DARK)
        self.style.configure('Panel.TFrame', background=BG_PANEL)
        
        self.style.configure('TLabel', background=BG_DARK, foreground=TEXT_LIGHT, font=("Segoe UI", 10))
        self.style.configure('Title.TLabel', font=("Segoe UI", 16, "bold"), foreground=ACCENT_BLUE)
        self.style.configure('Header.TLabel', font=("Segoe UI", 12, "bold"), foreground=TEXT_LIGHT, background=BG_PANEL)
        self.style.configure('Panel.TLabel', background=BG_PANEL, foreground=TEXT_LIGHT)
        self.style.configure('Muted.TLabel', background=BG_PANEL, foreground=TEXT_MUTED, font=("Segoe UI", 9))

        self.style.configure('TButton',
                             background=BG_PANEL,
                             foreground=TEXT_LIGHT,
                             borderwidth=1,
                             bordercolor=BG_PANEL,
                             font=("Segoe UI", 10, "bold"),
                             padding=[12, 6])
        self.style.map('TButton',
                       background=[('active', ACCENT_BLUE), ('hover', ACCENT_BLUE)],
                       foreground=[('active', BG_DARK), ('hover', BG_DARK)])

        self.style.configure('Accent.TButton', background=ACCENT_BLUE, foreground=BG_DARK)
        self.style.map('Accent.TButton', background=[('active', TEXT_LIGHT)])
        self.style.configure('TEntry', fieldbackground=BG_PANEL, foreground=TEXT_LIGHT, borderwidth=0)

    def build_ui(self):
        # Header banner
        header = ttk.Frame(self.root, padding=10)
        header.pack(fill=tk.X, side=tk.TOP)
        ttk.Label(header, text="♟️ SMART CHESS ARENA vs MINIMAX AI", style='Title.TLabel').pack(side=tk.LEFT, padx=10)

        main_container = ttk.Frame(self.root, padding=15)
        main_container.pack(fill=tk.BOTH, expand=True)

        # Left (Controls), Center (Board), Right (Captured & Move Log)
        left_ctrl = ttk.Frame(main_container, style='Panel.TFrame', padding=15, width=280)
        left_ctrl.pack(side=tk.LEFT, fill=tk.BOTH, padx=(0, 10))
        left_ctrl.pack_propagate(False)

        center_board_panel = ttk.Frame(main_container, padding=5)
        center_board_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        right_panel = ttk.Frame(main_container, style='Panel.TFrame', padding=15, width=280)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(10, 0))
        right_panel.pack_propagate(False)

        # --- Left Column: Controls ---
        ttk.Label(left_ctrl, text="⚔️ AI Chess Arena", style='Header.TLabel').pack(anchor=tk.W, pady=(0, 10))

        self.turn_indicator_lbl = tk.Label(
            left_ctrl, textvariable=self.chess_status_text,
            font=("Segoe UI", 11, "bold"), bg=BG_PANEL, fg=ACCENT_BLUE,
            relief=tk.FLAT, bd=0, anchor="w"
        )
        self.turn_indicator_lbl.pack(fill=tk.X, pady=(0, 15))

        # Setup Difficulty Frame
        ttk.Label(left_ctrl, text="AI Difficulty:", style='Panel.TLabel', font=("Segoe UI", 10, "bold")).pack(anchor=tk.W, pady=(5, 2))
        self.chess_diff_combo = ttk.Combobox(left_ctrl, values=["Easy", "Medium", "Hard"], state="readonly", font=("Segoe UI", 10))
        self.chess_diff_combo.set("Medium")
        self.chess_diff_combo.pack(fill=tk.X, pady=(0, 15))
        self.chess_diff_combo.bind("<<ComboboxSelected>>", self.on_chess_difficulty_changed)

        # Action Buttons
        ttk.Button(left_ctrl, text="🔄 Restart Game", command=self.reset_chess_game).pack(fill=tk.X, pady=5)
        ttk.Button(left_ctrl, text="↩️ Undo Move", command=self.undo_chess_move).pack(fill=tk.X, pady=5)
        ttk.Button(left_ctrl, text="🔄 Flip Board Colors", command=self.flip_chess_board).pack(fill=tk.X, pady=5)

        # Gameplay instructions
        instructions = ttk.Label(
            left_ctrl, text="💡 **How to Play:**\nClick a piece of your color to select it (legal moves will highlight in blue). Then click a highlighted destination square to make your move.",
            style='Panel.TLabel', font=("Segoe UI", 9), wraplength=250, foreground=TEXT_MUTED
        )
        instructions.pack(side=tk.BOTTOM, fill=tk.X, pady=10)

        # --- Center: Chessboard Graphic Canvas ---
        self.chess_canvas = tk.Canvas(
            center_board_panel, width=480, height=480,
            bg=BG_DARK, bd=0, highlightthickness=2, highlightbackground=BG_PANEL
        )
        self.chess_canvas.pack(anchor=tk.CENTER, expand=True)
        self.chess_canvas.bind("<Button-1>", self.on_board_clicked)

        # --- Right Panel: Captured Pieces & History ---
        ttk.Label(right_panel, text="📋 Game Details", style='Header.TLabel').pack(anchor=tk.W, pady=(0, 10))

        # Captured pieces frame
        captured_frame = tk.Frame(right_panel, bg=BG_DARK, bd=1, relief=tk.SOLID, padx=8, pady=8)
        captured_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(captured_frame, text="Captured Pieces:", background=BG_DARK, font=("Segoe UI", 9, "bold")).pack(anchor=tk.W)
        self.captured_white_lbl = ttk.Label(captured_frame, text="White: None", background=BG_DARK, foreground=TEXT_LIGHT)
        self.captured_white_lbl.pack(anchor=tk.W, pady=(2, 0))
        self.captured_black_lbl = ttk.Label(captured_frame, text="Black: None", background=BG_DARK, foreground=TEXT_MUTED)
        self.captured_black_lbl.pack(anchor=tk.W, pady=(2, 0))

        # Move History Scrolled Text
        ttk.Label(right_panel, text="Move Log:", style='Panel.TLabel', font=("Segoe UI", 10, "bold")).pack(anchor=tk.W, pady=(5, 2))
        self.chess_log_area = scrolledtext.ScrolledText(
            right_panel, wrap=tk.WORD, state='disabled',
            bg=BG_DARK, fg=TEXT_LIGHT, font=("Consolas", 10),
            bd=0, highlightthickness=1, highlightbackground=BG_PANEL, height=18
        )
        self.chess_log_area.pack(fill=tk.BOTH, expand=True)

        # Draw the initial board
        self.draw_chess_board()

    def draw_chess_board(self):
        self.chess_canvas.delete("all")
        sq_size = 60

        # Highlighting legal squares of the currently selected piece
        legal_destinations = []
        if self.chess_selected_square is not None:
            for move in self.chess_board.legal_moves:
                if move.from_square == self.chess_selected_square:
                    legal_destinations.append(move.to_square)

        for rank in range(8):
            for file in range(8):
                draw_rank = rank if self.chess_player_color == chess.BLACK else 7 - rank
                draw_file = 7 - file if self.chess_player_color == chess.BLACK else file
                
                square_idx = chess.square(draw_file, draw_rank)

                x1 = file * sq_size
                y1 = rank * sq_size
                x2 = x1 + sq_size
                y2 = y1 + sq_size

                is_light = (rank + file) % 2 == 0
                bg_col = BOARD_LIGHT if is_light else BOARD_DARK

                if square_idx == self.chess_selected_square:
                    bg_col = "#7DD3FC"  # Sky blue select highlight
                elif square_idx in legal_destinations:
                    bg_col = "#93C5FD" if is_light else "#60A5FA"  # Legal moves highlights

                self.chess_canvas.create_rectangle(
                    x1, y1, x2, y2, fill=bg_col, outline=""
                )

                piece = self.chess_board.piece_at(square_idx)
                if piece:
                    piece_char = piece.symbol()
                    unicode_symbol = UNICODE_PIECES.get(piece_char, piece_char)
                    piece_color = "#FFFFFF" if piece.color == chess.WHITE else "#111111"
                    
                    self.chess_canvas.create_text(
                        x1 + sq_size/2, y1 + sq_size/2,
                        text=unicode_symbol,
                        fill=piece_color,
                        font=("DejaVu Sans", 34) if piece.color == chess.WHITE else ("Segoe UI Symbol", 34),
                        tags="piece"
                    )

        self.update_captured_pieces()

    def update_captured_pieces(self):
        initial_pieces = {
            'P': 8, 'N': 2, 'B': 2, 'R': 2, 'Q': 1,
            'p': 8, 'n': 2, 'b': 2, 'r': 2, 'q': 1
        }
        current_pieces = {k: 0 for k in initial_pieces}
        
        for square in chess.SQUARES:
            piece = self.chess_board.piece_at(square)
            if piece and piece.piece_type != chess.KING:
                current_pieces[piece.symbol()] += 1

        white_captured = []
        black_captured = []

        for char, init_count in initial_pieces.items():
            current_count = current_pieces.get(char, 0)
            missing = init_count - current_count
            if missing > 0:
                unicode_piece = UNICODE_PIECES.get(char, char)
                if char.isupper():
                    black_captured.extend([unicode_piece] * missing)
                else:
                    white_captured.extend([unicode_piece] * missing)

        white_text = "White captures: " + (" ".join(white_captured) if white_captured else "None")
        black_text = "Black captures: " + (" ".join(black_captured) if black_captured else "None")

        self.captured_white_lbl.config(text=white_text)
        self.captured_black_lbl.config(text=black_text)

    def on_board_clicked(self, event):
        if self.chess_board.is_game_over():
            return

        is_player_turn = (self.chess_board.turn == self.chess_player_color)
        if not is_player_turn:
            return

        sq_size = 60
        file = event.x // sq_size
        rank = event.y // sq_size

        if file < 0 or file > 7 or rank < 0 or rank > 7:
            return

        clicked_rank = rank if self.chess_player_color == chess.BLACK else 7 - rank
        clicked_file = 7 - file if self.chess_player_color == chess.BLACK else file
        
        clicked_square = chess.square(clicked_file, clicked_rank)
        piece = self.chess_board.piece_at(clicked_square)

        # 1. Select player's own piece
        if piece and piece.color == self.chess_player_color:
            self.chess_selected_square = clicked_square
            self.draw_chess_board()
            return

        # 2. Make move
        if self.chess_selected_square is not None:
            move = chess.Move(self.chess_selected_square, clicked_square)
            
            is_pawn = self.chess_board.piece_at(self.chess_selected_square).piece_type == chess.PAWN
            is_promo_rank = chess.square_rank(clicked_square) in (0, 7)
            if is_pawn and is_promo_rank:
                move.promotion = chess.QUEEN # Auto-queen promotion

            if move in self.chess_board.legal_moves:
                self.chess_game_history.append(self.chess_board.copy())
                san_str = self.chess_board.san(move)
                self.chess_board.push(move)
                self.append_move_log(move, san_str=san_str)
                
                self.chess_selected_square = None
                self.draw_chess_board()
                
                if self.check_chess_game_over():
                    return

                self.chess_status_text.set("Computer thinking... 🤖")
                self.turn_indicator_lbl.config(fg=ACCENT_RED)
                self.root.update_idletasks()
                
                self.root.after(400, self.trigger_ai_move)
            else:
                self.chess_selected_square = None
                self.draw_chess_board()

    def trigger_ai_move(self):
        if self.chess_board.is_game_over():
            return
            
        ai_move_val = get_ai_move(self.chess_board, self.chess_ai_difficulty)
        if ai_move_val:
            san_str = self.chess_board.san(ai_move_val)
            self.chess_board.push(ai_move_val)
            self.append_move_log(ai_move_val, san_str=san_str, is_ai=True)
            
        self.chess_status_text.set("Your Turn (White)" if self.chess_player_color == chess.WHITE else "Your Turn (Black)")
        self.turn_indicator_lbl.config(fg=ACCENT_BLUE)
        
        self.draw_chess_board()
        self.check_chess_game_over()

    def check_chess_game_over(self):
        if self.chess_board.is_game_over():
            result = self.chess_board.result()
            
            if self.chess_board.is_checkmate():
                losing_color = self.chess_board.turn
                winner = "Computer (AI)" if losing_color == self.chess_player_color else "You"
                status = f"🏆 Checkmate! {winner} Wins!"
                color = ACCENT_GREEN if winner == "You" else ACCENT_RED
            elif self.chess_board.is_stalemate():
                status = "🤝 Draw by Stalemate!"
                color = ACCENT_YELLOW
            elif self.chess_board.is_insufficient_material():
                status = "🤝 Draw by Insufficient Material!"
                color = ACCENT_YELLOW
            else:
                status = f"🏁 Game Over! Result: {result}"
                color = TEXT_MUTED

            self.chess_status_text.set(status)
            self.turn_indicator_lbl.config(fg=color)
            messagebox.showinfo("Game Over", f"The game has concluded!\nResult: {status}")
            return True
            
        elif self.chess_board.is_check():
            self.chess_status_text.set("⚠️ CHECK!")
            self.turn_indicator_lbl.config(fg=ACCENT_YELLOW)
            return False
            
        return False

    def reset_chess_game(self):
        if messagebox.askyesno("Restart Game", "Are you sure you want to restart the chess match?"):
            self.chess_board = chess.Board()
            self.chess_selected_square = None
            self.chess_game_history.clear()
            self.chess_status_text.set("Your Turn (White)" if self.chess_player_color == chess.WHITE else "Your Turn (Black)")
            self.turn_indicator_lbl.config(fg=ACCENT_BLUE)
            
            self.chess_log_area.config(state='normal')
            self.chess_log_area.delete("1.0", tk.END)
            self.chess_log_area.config(state='disabled')
            
            self.draw_chess_board()
            
            if self.chess_player_color == chess.BLACK:
                self.chess_status_text.set("Computer thinking... 🤖")
                self.turn_indicator_lbl.config(fg=ACCENT_RED)
                self.root.update_idletasks()
                self.root.after(400, self.trigger_ai_move)

    def undo_chess_move(self):
        if len(self.chess_game_history) >= 1:
            self.chess_board = self.chess_game_history.pop()
            self.chess_selected_square = None
            self.chess_status_text.set("Your Turn (White)" if self.chess_player_color == chess.WHITE else "Your Turn (Black)")
            self.turn_indicator_lbl.config(fg=ACCENT_BLUE)
            
            self.rebuild_move_log()
            self.draw_chess_board()
        else:
            messagebox.showinfo("Undo", "No moves to undo!")

    def flip_chess_board(self):
        self.chess_player_color = chess.BLACK if self.chess_player_color == chess.WHITE else chess.WHITE
        self.chess_board = chess.Board()
        self.chess_selected_square = None
        self.chess_game_history.clear()
        self.chess_status_text.set("Your Turn (White)" if self.chess_player_color == chess.WHITE else "Your Turn (Black)")
        self.turn_indicator_lbl.config(fg=ACCENT_BLUE)
        
        self.chess_log_area.config(state='normal')
        self.chess_log_area.delete("1.0", tk.END)
        self.chess_log_area.config(state='disabled')
        
        self.draw_chess_board()
        
        if self.chess_player_color == chess.BLACK:
            self.chess_status_text.set("Computer thinking... 🤖")
            self.turn_indicator_lbl.config(fg=ACCENT_RED)
            self.root.update_idletasks()
            self.root.after(400, self.trigger_ai_move)

    def on_chess_difficulty_changed(self, event):
        self.chess_ai_difficulty = self.chess_diff_combo.get()

    def append_move_log(self, move, san_str=None, is_ai=False):
        self.chess_log_area.config(state='normal')
        move_num = (len(self.chess_board.move_stack) + 1) // 2
        move_str = san_str if san_str else move.uci()
        
        if not is_ai:
            log_text = f"{move_num}. {move_str:<8}"
            self.chess_log_area.insert(tk.END, log_text)
        else:
            log_text = f"{move_str}\n"
            self.chess_log_area.insert(tk.END, log_text)
            
        self.chess_log_area.see(tk.END)
        self.chess_log_area.config(state='disabled')

    def rebuild_move_log(self):
        self.chess_log_area.config(state='normal')
        self.chess_log_area.delete("1.0", tk.END)
        
        temp_board = chess.Board()
        for idx, move in enumerate(self.chess_board.move_stack):
            move_num = (idx + 2) // 2
            san_str = temp_board.san(move)
            temp_board.push(move)
            
            if idx % 2 == 0:
                self.chess_log_area.insert(tk.END, f"{move_num}. {san_str:<8}")
            else:
                self.chess_log_area.insert(tk.END, f"{san_str}\n")
                
        self.chess_log_area.see(tk.END)
        self.chess_log_area.config(state='disabled')


if __name__ == "__main__":
    root = tk.Tk()
    app = ChessGameGUI(root)
    root.mainloop()
