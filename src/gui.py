"""
BACKGAMMON - REAL BOARD v2 - Tkinter Version (Responsive Centered Layout)
Layout:  [ BOARD (left, 900px) ]  [ SIDE PANEL (right, 320px) ]
Nothing overlaps. Dice live in the panel, not on the buttons.
Points:  1-6 bottom-right -> 7-12 bottom-left -> 13-18 top-left -> 19-24 top-right
White (YOU) moves 24 -> 1, bears off from 1-6. Black (AI) moves 1 -> 24.
"""
import tkinter as tk
import random
import sys
import time

W, H = 1240, 800

def rgb(c):
    return f"#{c[0]:02x}{c[1]:02x}{c[2]:02x}"

# --- colours: real felt / wood look
BG        = rgb((18, 14, 20))
WOOD      = rgb((101, 58, 28))
WOOD_L    = rgb((142, 88, 48))
FELT      = rgb((196, 152, 96))
TRI_DARK  = rgb((148, 52, 42))
TRI_LIGHT = rgb((238, 210, 165))
BAR_C     = rgb((62, 36, 20))
WHITE     = rgb((248, 244, 236))
BLACK     = rgb((28, 24, 28))
GOLD      = rgb((255, 196, 60))
GREEN     = rgb((46, 204, 113))
GREEN_D   = rgb((30, 160, 85))
BLUE      = rgb((52, 152, 219))
PURPLE    = rgb((142, 68, 173))
GREY      = rgb((120, 115, 120))
PANEL     = rgb((32, 26, 34))
PANEL2    = rgb((44, 36, 48))

# Board geometry - ONE source of truth (logical 1240x800 space)
BX, BY = 24, 82          # board top-left (leaves clean room for header)
BW, BH = 880, 610        # board size
BAR_W  = 56
TRI_H  = 255
PW     = (BW - BAR_W) / 12  # point width
PR     = 23                  # checker radius

def point_xy(point):
    """point 1..24 -> (x, y_top, is_top). 1=bottom-right, 24=top-right."""
    assert 1 <= point <= 24
    if point <= 6:      # bottom-right: 1 far right, 6 near bar
        col = 6 - point
        x = BX + (BW + BAR_W)/2 + col*PW
        return x, BY + BH, False
    if point <= 12:     # bottom-left: 7 near bar, 12 far left
        col = point - 7
        x = BX + col*PW
        return x, BY + BH, False
    if point <= 18:     # top-left: 13 far left, 18 near bar
        col = point - 13
        x = BX + col*PW
        return x, BY, True
    # top-right: 19 near bar, 24 far right
    col = point - 19
    x = BX + (BW + BAR_W)/2 + col*PW
    return x, BY, True

def checker_xy(point, idx):
    x, y_edge, is_top = point_xy(point)
    cx = x + PW/2
    if is_top:
        cy = BY + 24 + idx*(PR*2+3)
        if cy > BY + TRI_H: cy = BY + TRI_H - 8
    else:
        cy = BY + BH - 24 - idx*(PR*2+3)
        if cy < BY + BH - TRI_H: cy = BY + BH - TRI_H + 8
    return cx, cy

# ---------------------------------------------------------------- ENGINE (correct rules)
class Engine:
    def __init__(self): self.reset()
    def reset(self):
        self.board=[0]*24
        def setp(p,n): self.board[p-1]=n
        setp(24, 2); setp(13, 5); setp(8, 3); setp(6, 5)    # White
        setp(1, -2); setp(12, -5); setp(17, -3); setp(19, -5) # Black
        self.bar={1:0,-1:0}; self.off={1:0,-1:0}
        self.turn=1; self.dice=[]; self.used=[]; self.must_roll=True
        self.log=[]
    def roll(self):
        a,b=random.randint(1,6),random.randint(1,6)
        self.dice=[a,b,a,b] if a==b else [a,b]
        self.used=[False]*len(self.dice); self.must_roll=False
        return (a,b)
    def remaining(self): return [d for d,u in zip(self.dice,self.used) if not u]
    def home_all(self,p):
        rng=range(1,7) if p==1 else range(19,25)
        for pt in range(1,25):
            if pt in rng: continue
            v=self.board[pt-1]
            if p==1 and v>0: return False
            if p==-1 and v<0: return False
        return self.bar[p]==0
    def legal_moves(self):
        moves=[]; p=self.turn
        if not self.remaining(): return moves
        if self.bar[p]:
            for di,d in enumerate(self.dice):
                if self.used[di]: continue
                dest=(25-d) if p==1 else d
                v=self.board[dest-1]
                if v==0 or (v>0)==(p==1) or abs(v)==1:
                    moves.append(('bar',dest,di))
            return moves
        for src in range(1,25):
            v=self.board[src-1]
            if p==1 and v<=0: continue
            if p==-1 and v>=0: continue
            for di,d in enumerate(self.dice):
                if self.used[di]: continue
                dest=src-d if p==1 else src+d
                if dest<1 or dest>24:
                    if self.home_all(p):
                        if p==1:
                            if dest==0 or all(self.board[j-1]<=0 for j in range(1,src)):
                                moves.append((src,'off',di))
                        else:
                            if dest==25 or all(self.board[j-1]>=0 for j in range(src+1,25)):
                                moves.append((src,'off',di))
                    continue
                dv=self.board[dest-1]
                if dv==0 or (dv>0)==(p==1) or abs(dv)==1:
                    moves.append((src,dest,di))
        return moves
    def do_move(self,frm,to,di):
        p=self.turn
        if frm=='bar': self.bar[p]-=1
        else: self.board[frm-1]-=p
        if to=='off': self.off[p]+=1
        else:
            if self.board[to-1]!=0 and (self.board[to-1]>0)!=(p==1):
                self.bar[-p]+=1; self.board[to-1]=0
            self.board[to-1]+=p
        self.used[di]=True
        if not self.remaining():
            self.turn=-p; self.must_roll=True
    def winner(self):
        if self.off[1]==15: return 1
        if self.off[-1]==15: return -1
        return 0

# ---------------------------------------------------------------- GUI (Tkinter)
class GUI:
    def __init__(self, ai_fn=None):
        self.root = tk.Tk()
        self.root.title("Backgammon AI")
        self.root.geometry(f"{W}x{H}")
        self.root.configure(bg=BG)
        self.fullscreen = True
        self.root.attributes("-fullscreen", True)

        self.canvas = tk.Canvas(self.root, width=W, height=H, bg=BG, highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self._scale = 1.0
        self._ox = 0.0
        self._oy = 0.0

        self.eng = Engine()
        self.ai_fn = ai_fn
        self.selected = None
        self.legal = []
        self.hint = None
        self.msg = "Welcome! Click ROLL DICE."
        self.dice_vals = (6, 2)
        self.dice_anim = 0
        self.ai_timer = 0
        self.buttons = {}
        self.history = []
        self.snapshots = []

        self.canvas.bind("<Button-1>", self._handle_click)
        self.root.bind("<F11>", self._toggle_fullscreen)
        self.root.bind("<Escape>", self._exit_fullscreen)

    def _toggle_fullscreen(self, event=None):
        self.fullscreen = not self.fullscreen
        self.root.attributes("-fullscreen", self.fullscreen)

    def _exit_fullscreen(self, event=None):
        if self.fullscreen:
            self.fullscreen = False
            self.root.attributes("-fullscreen", False)

    def _font(self, size, bold=False):
        s = max(7, int(round(size * self._scale)))
        return ("Arial", s, "bold") if bold else ("Arial", s)

    def _sx(self, x):
        return self._ox + x * self._scale

    def _sy(self, y):
        return self._oy + y * self._scale

    def _sw(self, v):
        return v * self._scale

    def _pts(self, coords):
        out = []
        for i in range(0, len(coords), 2):
            out.append(self._sx(coords[i]))
            out.append(self._sy(coords[i+1]))
        return out

    def _fitted_text(self, x, y, text, max_w_logical, max_h_logical, base_size, bold=False, fill=WHITE, anchor="w", wrap_logical=None):
        max_w = max(8.0, self._sw(max_w_logical))
        max_h = max(8.0, self._sw(max_h_logical))
        wrap_px = max(12.0, self._sw(wrap_logical)) if wrap_logical else 0

        pt_size = max(7, int(round(base_size * self._scale)))
        kwargs = {"text": text, "fill": fill, "anchor": anchor}
        if wrap_px > 0:
            kwargs["width"] = wrap_px

        txt_id = self.canvas.create_text(
            self._sx(x), self._sy(y),
            font=("Arial", pt_size, "bold") if bold else ("Arial", pt_size),
            **kwargs
        )
        while pt_size > 6:
            bbox = self.canvas.bbox(txt_id)
            if not bbox:
                break
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]
            if tw <= max_w and th <= max_h:
                break
            pt_size -= 1
            self.canvas.itemconfig(
                txt_id,
                font=("Arial", pt_size, "bold") if bold else ("Arial", pt_size)
            )
        return txt_id

    def _check_winner(self):
        w = self.eng.winner()
        if w == 1:
            self.selected = None
            self.legal = []
            self.msg = "🎉 YOU WIN! All your checkers are borne off. Click New Game."
            return True
        if w == -1:
            self.selected = None
            self.legal = []
            self.msg = "🏆 AI WINS! All AI checkers are borne off. Click New Game."
            return True
        return False

    # --- Drawing Helpers (in logical coordinates)
    def round_rect(self, x1, y1, x2, y2, r=12, **kwargs):
        points = [
            x1+r, y1,
            x2-r, y1,
            x2, y1,
            x2, y1+r,
            x2, y2-r,
            x2, y2,
            x2-r, y2,
            x1+r, y2,
            x1, y2,
            x1, y2-r,
            x1, y1+r,
            x1, y1
        ]
        if "width" in kwargs:
            kwargs["width"] = max(1.0, self._sw(kwargs["width"]))
        return self.canvas.create_polygon(self._pts(points), smooth=True, **kwargs)

    def die(self, x, y, val, size=52):
        self.round_rect(x, y, x+size, y+size, r=11, fill=WHITE, outline=rgb((200,200,200)), width=2)
        pips = {
            1: [(0,0)],
            2: [(-1,-1),(1,1)],
            3: [(-1,-1),(0,0),(1,1)],
            4: [(-1,-1),(-1,1),(1,-1),(1,1)],
            5: [(-1,-1),(-1,1),(0,0),(1,-1),(1,1)],
            6: [(-1,-1),(-1,0),(-1,1),(1,-1),(1,0),(1,1)]
        }
        pip_r = max(2.0, self._sw(5.2))
        for dx, dy in pips[val]:
            cx = self._sx(x + size/2 + dx*size/4)
            cy = self._sy(y + size/2 + dy*size/4)
            self.canvas.create_oval(cx-pip_r, cy-pip_r, cx+pip_r, cy+pip_r, fill=BLACK, outline="")

    def btn(self, key, x, y, w, h, label, enabled=True, color=GREEN_D):
        c = color if enabled else rgb((90,85,90))
        self.buttons[key] = ((x, y, x+w, y+h), enabled)
        self.round_rect(x, y, x+w, y+h, r=11, fill=c, outline="")
        self._fitted_text(
            x + w/2, y + h/2, label,
            max_w_logical=w - 16, max_h_logical=h - 8,
            base_size=12, bold=True, fill=WHITE, anchor="center"
        )

    def panel_box(self, x, y, w, h):
        self.round_rect(x, y, x+w, y+h, r=13, fill=PANEL2, outline="")

    def draw(self):
        c = self.canvas
        cw = max(1, c.winfo_width())
        ch = max(1, c.winfo_height())

        # Fit 1240x800 cleanly and center inside the actual window/screen
        self._scale = min(cw / W, ch / H)
        self._ox = (cw - W * self._scale) / 2.0
        self._oy = (ch - H * self._scale) / 2.0

        c.delete("all")
        c.create_rectangle(0, 0, cw, ch, fill=BG, outline="")

        # Header Title & Subtitle - full visibility above board
        self._fitted_text(
            BX, 10, "BACKGAMMON",
            max_w_logical=BW, max_h_logical=36,
            base_size=22, bold=True, fill=WHITE, anchor="nw"
        )
        self._fitted_text(
            BX, 48, "Human (White)  vs  AI (Black)  •  Click a checker, then a glowing point",
            max_w_logical=BW, max_h_logical=22,
            base_size=10, bold=False, fill=GREY, anchor="nw"
        )

        # ---- BOARD FRAME
        self.round_rect(BX-10, BY-10, BX+BW+10, BY+BH+10, r=16, fill=WOOD, outline="")
        c.create_rectangle(self._sx(BX), self._sy(BY), self._sx(BX+BW), self._sy(BY+BH), fill=FELT, outline="")

        # Triangles
        for pt in range(1, 25):
            x, y_edge, is_top = point_xy(pt)
            col = TRI_DARK if ((pt-1) % 2 == 0) else TRI_LIGHT
            if is_top:
                pts = [x, BY, x+PW, BY, x+PW/2, BY+TRI_H]
            else:
                pts = [x, BY+BH, x+PW, BY+BH, x+PW/2, BY+BH-TRI_H]
            c.create_polygon(self._pts(pts), fill=col, outline="")

            num_y = BY + 13 if is_top else BY + BH - 13
            c.create_text(self._sx(x + PW/2), self._sy(num_y), text=str(pt), fill=rgb((90,60,30)), font=self._font(10))

        # Bar
        bar_x = BX + (BW - BAR_W) / 2
        c.create_rectangle(self._sx(bar_x), self._sy(BY), self._sx(bar_x+BAR_W), self._sy(BY+BH), fill=BAR_C, outline="")
        c.create_text(self._sx(bar_x + BAR_W/2), self._sy(BY + BH/2), text="BAR", fill=WHITE, font=self._font(10))

        # Legal destinations - GREEN outline on triangle + dot
        for (frm, to, di) in self.legal:
            if to == 'off':
                self.round_rect(BX+BW-65, BY+BH-65, BX+BW-5, BY+BH-5, r=10, fill="", outline=GREEN, width=4)
                c.create_text(self._sx(BX+BW-35), self._sy(BY+BH-35), text="OFF", fill=GREEN, font=self._font(10))
            else:
                x, _, is_top = point_xy(to)
                if is_top:
                    pts = [x, BY, x+PW, BY, x+PW/2, BY+TRI_H]
                    dot_y = BY + TRI_H + 16
                else:
                    pts = [x, BY+BH, x+PW, BY+BH, x+PW/2, BY+BH-TRI_H]
                    dot_y = BY + BH - TRI_H - 16
                c.create_polygon(self._pts(pts), fill="", outline=GREEN, width=max(1.0, self._sw(4)))
                c.create_oval(
                    self._sx(x+PW/2-9), self._sy(dot_y-9), self._sx(x+PW/2+9), self._sy(dot_y+9),
                    fill=GREEN, outline=""
                )

        # Checkers
        for pt in range(1, 25):
            n = self.eng.board[pt-1]
            if n == 0: continue
            col = WHITE if n > 0 else BLACK
            pip_col = rgb((200,200,200)) if n < 0 else rgb((80,80,80))
            for k in range(abs(n)):
                cx, cy = checker_xy(pt, k)
                if self.selected == pt:
                    c.create_oval(
                        self._sx(cx-(PR+5)), self._sy(cy-(PR+5)), self._sx(cx+(PR+5)), self._sy(cy+(PR+5)),
                        fill=GOLD, outline=""
                    )
                c.create_oval(
                    self._sx(cx-PR), self._sy(cy-PR), self._sx(cx+PR), self._sy(cy+PR),
                    fill=col, outline=rgb((60,60,60)), width=max(1.0, self._sw(2))
                )
                c.create_oval(
                    self._sx(cx-4), self._sy(cy-4), self._sx(cx+4), self._sy(cy+4),
                    fill=pip_col, outline=""
                )

        # Bar checkers
        for p in (1, -1):
            for k in range(self.eng.bar[p]):
                cx = bar_x + BAR_W/2
                cy = (BY + BH/2 - 70 if p == 1 else BY + BH/2 + 70) + k*10
                col = WHITE if p == 1 else BLACK
                if self.selected == 'bar' and p == 1:
                    c.create_oval(
                        self._sx(cx-(PR+5)), self._sy(cy-(PR+5)), self._sx(cx+(PR+5)), self._sy(cy+(PR+5)),
                        fill=GOLD, outline=""
                    )
                c.create_oval(
                    self._sx(cx-PR), self._sy(cy-PR), self._sx(cx+PR), self._sy(cy+PR),
                    fill=col, outline=rgb((60,60,60)), width=max(1.0, self._sw(2))
                )

        # Winner banner on board when game ends
        w = self.eng.winner()
        if w != 0:
            banner_txt = "🎉 YOU WIN! Click 'New Game' to play again." if w == 1 else "🏆 AI WINS! Click 'New Game' to play again."
            banner_col = GREEN_D if w == 1 else rgb((190, 45, 45))
            bx1, by1 = BX + 90, BY + BH/2 - 36
            bx2, by2 = BX + BW - 90, BY + BH/2 + 36
            self.round_rect(bx1, by1, bx2, by2, r=14, fill=PANEL, outline=banner_col, width=3)
            self._fitted_text(
                (bx1 + bx2) / 2, (by1 + by2) / 2, banner_txt,
                max_w_logical=(bx2 - bx1) - 24, max_h_logical=44,
                base_size=15, bold=True, fill=WHITE, anchor="center"
            )

        # ---- SIDE PANEL (fits cleanly inside BH = 610)
        PX = BX + BW + 24
        PW2 = W - PX - 24
        PY = BY
        self.round_rect(PX-12, PY-10, PX+PW2+12, PY+BH+10, r=16, fill=PANEL, outline="")

        # Turn banner - auto-fitted to PW2
        turn_txt = "YOUR TURN  •  WHITE" if self.eng.turn == 1 else "AI TURN  •  BLACK"
        tc = GREEN if self.eng.turn == 1 else rgb((230,120,60))
        self.panel_box(PX, PY, PW2, 44)
        self._fitted_text(
            PX + 10, PY + 22, turn_txt,
            max_w_logical=PW2 - 20, max_h_logical=32,
            base_size=12, bold=True, fill=tc, anchor="w"
        )

        # Dedicated Move / Status Box right below Turn banner
        msg_y = PY + 50
        msg_h = 54
        self.panel_box(PX, msg_y, PW2, msg_h)
        self._fitted_text(
            PX + 10, msg_y + msg_h/2, self.msg,
            max_w_logical=PW2 - 20, max_h_logical=msg_h - 10,
            base_size=10, bold=False, fill=WHITE, anchor="w", wrap_logical=PW2 - 20
        )

        # Dice box
        dice_y = PY + 110
        dice_h = 92
        self.panel_box(PX, dice_y, PW2, dice_h)
        self._fitted_text(
            PX + 10, dice_y + 12, "DICE",
            max_w_logical=80, max_h_logical=16,
            base_size=9.5, bold=False, fill=GREY, anchor="w"
        )
        d1, d2 = self.dice_vals
        if self.dice_anim > 0:
            d1, d2 = random.randint(1,6), random.randint(1,6)
            self.dice_anim -= 1
        self.die(PX + 12, dice_y + 28, d1, size=50)
        self.die(PX + 72, dice_y + 28, d2, size=50)
        rem = self.eng.remaining()
        rem_str = f"Left: {rem if rem else '—'}"
        self._fitted_text(
            PX + 132, dice_y + 53, rem_str,
            max_w_logical=PW2 - 140, max_h_logical=36,
            base_size=10, bold=False, fill=WHITE, anchor="w", wrap_logical=PW2 - 140
        )

        # Score / off box
        off_y = PY + 208
        off_h = 94
        self.panel_box(PX, off_y, PW2, off_h)
        self._fitted_text(
            PX + 10, off_y + 12, "BORNE OFF",
            max_w_logical=PW2 - 20, max_h_logical=16,
            base_size=9.5, bold=False, fill=GREY, anchor="w"
        )
        self._fitted_text(
            PX + 10, off_y + 34, f"You  {self.eng.off[1]} / 15",
            max_w_logical=PW2 - 20, max_h_logical=20,
            base_size=11.5, bold=True, fill=WHITE, anchor="w"
        )
        self._fitted_text(
            PX + 10, off_y + 56, f"AI    {self.eng.off[-1]} / 15",
            max_w_logical=PW2 - 20, max_h_logical=20,
            base_size=11.5, bold=True, fill=rgb((200,200,200)), anchor="w"
        )
        self._fitted_text(
            PX + 10, off_y + 78, f"On bar — You: {self.eng.bar[1]}   AI: {self.eng.bar[-1]}",
            max_w_logical=PW2 - 20, max_h_logical=16,
            base_size=9.5, bold=False, fill=GOLD, anchor="w"
        )

        # Buttons (disabled after game ends except New Game / Exit)
        game_ended = self.eng.winner() != 0
        by = PY + 308
        self.btn("roll", PX, by,      PW2, 38, "🎲  ROLL DICE", enabled=(not game_ended and self.eng.turn==1 and self.eng.must_roll), color=GREEN_D)
        self.btn("hint", PX, by+43,   PW2, 36, "💡  Suggest Move", enabled=(not game_ended and self.eng.turn==1 and not self.eng.must_roll), color=BLUE)
        self.btn("end",  PX, by+84,   PW2, 36, "End Turn  →", enabled=(not game_ended and self.eng.turn==1 and not self.eng.must_roll), color=PURPLE)
        self.btn("new",  PX, by+125,  PW2, 36, "↻  New Game", enabled=True, color=rgb((70,70,75)))
        self.btn("quit", PX, by+166,  PW2, 36, "✕  Exit Game", enabled=True, color=rgb((190,45,45)))

        # Hint & Help text inside panel bounds
        info_y = by + 208
        if self.hint:
            self._fitted_text(
                PX + 4, info_y, f"Hint: {self.hint[0]} → {self.hint[1]}",
                max_w_logical=PW2 - 8, max_h_logical=16,
                base_size=9.5, bold=False, fill=GOLD, anchor="nw"
            )
            info_y += 16

        self._fitted_text(
            PX + 4, info_y, "How to play: Roll → click a checker",
            max_w_logical=PW2 - 8, max_h_logical=16,
            base_size=9, bold=False, fill=GREY, anchor="nw"
        )
        self._fitted_text(
            PX + 4, info_y + 16, "→ click a GREEN point → End Turn",
            max_w_logical=PW2 - 8, max_h_logical=16,
            base_size=9, bold=False, fill=GREY, anchor="nw"
        )

    def pick(self, mx, my):
        if any(m[1] == 'off' for m in self.legal):
            if BX+BW-65 <= mx <= BX+BW-5 and BY+BH-65 <= my <= BY+BH-5:
                return 'off'

        bar_x = BX + (BW - BAR_W) / 2
        if bar_x <= mx <= bar_x + BAR_W and BY <= my <= BY + BH:
            return 'bar'
        if not (BX <= mx <= BX + BW and BY <= my <= BY + BH):
            return None

        is_top = my < BY + BH / 2
        candidates = range(13, 25) if is_top else range(1, 13)
        for pt in candidates:
            x, _, _ = point_xy(pt)
            if x <= mx <= x + PW:
                return pt
        return None

    def _handle_click(self, event):
        lx = (event.x - self._ox) / self._scale
        ly = (event.y - self._oy) / self._scale
        self.on_click(lx, ly)

    def on_click(self, mx, my):
        for k, ((x1, y1, x2, y2), en) in self.buttons.items():
            if x1 <= mx <= x2 and y1 <= my <= y2 and en:
                return self.on_button(k)
        if self._check_winner():
            return
        if self.eng.turn != 1:
            self.msg = "Wait — AI is thinking..."
            return
        if self.eng.must_roll:
            self.msg = "Click ROLL DICE first!"
            return
        p = self.pick(mx, my)
        if p is None:
            return

        for (frm, to, di) in list(self.legal):
            if to == p and (frm == self.selected or (frm == 'bar' and self.selected == 'bar')):
                self.snapshots.append((list(self.eng.board), dict(self.eng.bar), dict(self.eng.off), self.eng.turn, list(self.eng.dice), list(self.eng.used)))
                self.eng.do_move(frm, to, di)
                self.selected = None
                self.legal = []
                self.hint = None
                if self._check_winner():
                    return
                self.msg = f"Moved {frm} → {to}.  Dice left: {self.eng.remaining()}"
                if not self.eng.remaining():
                    self.msg = "No dice left — click End Turn"
                elif not self.eng.legal_moves():
                    self.msg = "No legal moves — click End Turn"
                return

        if p == 'bar':
            if self.eng.bar[1] > 0:
                self.selected = 'bar'
                self.legal = [m for m in self.eng.legal_moves() if m[0] == 'bar']
                self.msg = "Bar selected — click a glowing entry point"
            return

        if isinstance(p, int) and self.eng.board[p-1] > 0:
            self.selected = p
            self.legal = [m for m in self.eng.legal_moves() if m[0] == p]
            self.msg = f"Point {p} selected — click a GREEN point" if self.legal else f"Point {p} has no move with these dice"
        else:
            self.selected = None
            self.legal = []

    def on_button(self, k):
        if k in ("roll", "hint", "end") and self._check_winner():
            return
        if k == "roll":
            d = self.eng.roll()
            self.dice_vals = d
            self.dice_anim = 14
            self.snapshots.clear()
            self.msg = f"You rolled {d[0]} and {d[1]} — click a checker"
            if not self.eng.legal_moves():
                self.msg = "No legal moves! Click End Turn"
        elif k == "hint":
            moves = self.eng.legal_moves()
            if moves:
                def score(m):
                    frm, to, di = m
                    s = 0
                    if to == 'off': s += 100
                    if to != 'off' and isinstance(to, int) and self.eng.board[to-1] != 0 and self.eng.board[to-1] < 0: s += 50
                    if isinstance(frm, int) and isinstance(to, int): s += abs(frm - to)
                    return s
                self.hint = max(moves, key=score)
                self.msg = f"Hint: move {self.hint[0]} → {self.hint[1]}"
            else:
                self.msg = "No moves available"
        elif k == "end":
            self.eng.turn = -1
            self.eng.must_roll = True
            self.selected = None
            self.legal = []
            self.msg = "AI is thinking..."
            self.ai_timer = time.time() + 0.6
        elif k == "new":
            self.eng.reset()
            self.selected = None
            self.legal = []
            self.hint = None
            self.msg = "New game — click ROLL DICE"
            self.dice_vals = (6, 2)
        elif k == "quit":
            self.root.destroy()
            sys.exit()

    def ai_step(self):
        if self._check_winner():
            return
        if self.eng.turn != -1 or time.time() < self.ai_timer:
            return
        if self.eng.must_roll:
            d = self.eng.roll()
            self.dice_vals = d
            self.dice_anim = 10
            self.msg = f"AI rolled {d[0]} and {d[1]}"
            self.ai_timer = time.time() + 0.8
            return
        moves = self.eng.legal_moves()
        if not moves:
            self.eng.turn = 1
            self.eng.must_roll = True
            self.msg = "AI has no moves — your turn, ROLL DICE"
            return
        m = None
        if self.ai_fn:
            try:
                m = self.ai_fn(self.eng)
            except Exception:
                m = None
        if not m:
            def score(m):
                frm, to, di = m
                s = random.random() * 5
                if to == 'off': s += 100
                if to != 'off' and isinstance(to, int) and self.eng.board[to-1] > 0: s += 50
                return s
            m = max(moves, key=score)
        if m not in moves:
            m = moves[0]
        self.eng.do_move(*m)
        if self._check_winner():
            return
        self.msg = f"AI moved {m[0]} → {m[1]}"
        self.ai_timer = time.time() + 0.7
        if self.eng.turn == 1:
            self.msg = "Your turn — click ROLL DICE"

    def _loop(self):
        self.ai_step()
        self.draw()
        self.root.after(16, self._loop)

    def run(self):
        self._loop()
        self.root.mainloop()

def run(ai_fn=None):
    GUI(ai_fn).run()

BackgammonGUI = GUI
BackgammonGui = GUI

if __name__ == "__main__":
    run()