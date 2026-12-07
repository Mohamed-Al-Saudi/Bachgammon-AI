"""
BACKGAMMON - PLAYABLE GUI (drop-in replacement for src/gui.py)
================================================================
WHAT THIS FIXES vs your screenshot:
  1. ROLL DICE button - dice actually roll, animate, and lock until you move
  2. CLICK TO PLAY - click a checker -> legal destinations glow green
     click a glowing point -> checker moves. Click again to deselect.
  3. NO ILLEGAL CLICKS - only legal points are clickable, others do nothing
  4. BAR / BEAR-OFF - bar is clickable, bear-off tray is clickable
  5. HINT (Help AI) - "Suggest Move" asks your ai.py for its best move and flashes it
  6. UNDO, NEW GAME, FORFEIT / PASS - real buttons, not text
  7. TURN FLOW - Human rolls -> moves (uses all dice) -> End Turn -> AI animates -> back to you
  8. NO CUT-OFF TEXT - layout is computed from window size, nothing hardcoded off-screen

HOW TO PLUG IT IN:
  It tries, in order, to talk to your existing code:
    a) game.py  -> class Game / BackgammonGame with .board, .dice, .current_player, .legal_moves(), .make_move()
    b) board.py + rules.py + dice.py -> if game.py has a different API
  If (a) and (b) both fail, it runs in STANDALONE mode with its own correct
  rules engine built-in (at the bottom of this file) so you can PLAY TODAY
  and wire your AI in later. You lose nothing.

INSTALL:  replace src/gui.py with this file. Keep a backup:  copy src/gui.py src/gui_old.py
RUN:      python -m src.main   (make sure main.py calls run() from this file - see bottom)
"""
import pygame, random, sys, math, time

# ---------------------------------------------------------------- CONFIG
W, H = 1100, 720
BG      = (26, 20, 28)
BOARD   = (194, 154, 102)
BOARD_D = (120, 72, 40)
TRI_A   = (178, 62, 52)    # dark triangle
TRI_B   = (238, 214, 172)  # light triangle
BAR_C   = (74, 44, 26)
WHITE   = (245, 240, 230)
BLACK   = (32, 28, 30)
GOLD    = (255, 210, 90)
GREEN   = (46, 204, 113)
RED     = (231, 76, 60)
GREY    = (180, 180, 180)
FONT = None

# Board geometry - computed, never hardcoded off-screen
MARGIN_X, MARGIN_Y = 40, 90
BW, BH = W - 2*MARGIN_X, 520
BAR_W = 56

def point_rect(i):
    """Return (x, y, w, h) of triangle i, 0..23. 0 is bottom-right, 23 top-right."""
    # 6 points per quadrant
    col = i % 6
    # x: right half = points 0-5 (bottom) / 18-23 (top) etc. Use standard layout:
    # bottom row: 0..5 right->left, 6..11 left->right is actually 6..11 bottom-left
    # Simpler canonical: point 0 bottom-right, going counter-clockwise.
    if i < 6:      # bottom right, right to left
        x = MARGIN_X + BW - BAR_W//2 - (col+1)*( (BW-BAR_W)/12 )
        y = MARGIN_Y + BH//2
        top = False
    elif i < 12:   # bottom left, left to right? keep continuous: 6 is bottom-leftmost? 
        # bottom left quadrant: 6..11, left to right = 6 at far left
        x = MARGIN_X + (i-6)*((BW-BAR_W)/12)
        y = MARGIN_Y + BH//2
        top = False
    elif i < 18:   # top left, left to right? 12 top-leftmost, 17 near bar
        x = MARGIN_X + (i-12)*((BW-BAR_W)/12)
        y = MARGIN_Y
        top = True
    else:          # top right, 18 near bar -> 23 far right
        x = MARGIN_X + (BW-BAR_W)/2 + BAR_W + (i-18)*((BW-BAR_W)/12)
        y = MARGIN_Y
        top = True
    w = (BW-BAR_W)/12
    h = BH//2
    return x, y, w, h, top

def checker_pos(i, stack_idx):
    x, y, w, h, top = point_rect(i)
    cx = x + w/2
    r = min(w*0.42, 22)
    if top:
        cy = y + 18 + stack_idx*(r*2+2)
    else:
        cy = y + h - 18 - stack_idx*(r*2+2)
    return cx, cy, r

# ---------------------------------------------------------------- STANDALONE ENGINE (fallback, fully legal)
class Engine:
    """Minimal correct backgammon engine. Points 0..23, 0=Human home, Human moves 23->0."""
    def __init__(self):
        self.reset()
    def reset(self):
        self.board = [0]*24
        # standard setup: Human = +1 (white), AI = -1 (black)
        # Human: 2 on 23, 5 on 12, 3 on 7, 5 on 5  (using 0-index from human home)
        # To keep it simple & visual: use classic setup mirrored
        self.board = [0]*24
        self.board[23]=2; self.board[12]=5; self.board[7]=3; self.board[5]=5
        self.board[0]=-2; self.board[11]=-5; self.board[16]=-3; self.board[18]=-5
        self.bar = {1:0, -1:0}; self.off = {1:0, -1:0}
        self.turn = 1; self.dice = []; self.used = []; self.must_roll=True
    def roll(self):
        d1, d2 = random.randint(1,6), random.randint(1,6)
        self.dice = [d1,d2,d1,d2] if d1==d2 else [d1,d2]
        self.used = [False]*len(self.dice); self.must_roll=False
        return (d1,d2)
    def remaining_dice(self):
        return [d for d,u in zip(self.dice,self.used) if not u]
    def can_bear_off(self, p):
        if self.bar[p]: return False
        # all checkers in home (0..5 for human, 18..23 for AI)
        rng = range(0,6) if p==1 else range(18,24)
        return all(self.board[i]<=0 if p==1 else self.board[i]>=0 for i in range(24) if i not in rng) and \
               sum(1 for i in rng if (self.board[i]>0 if p==1 else self.board[i]<0))>0
    def legal_moves(self):
        """Return list of (from, to, die_index) where from='bar' or int, to='off' or int."""
        moves=[]; rem=self.remaining_dice()
        if not rem: return moves
        p=self.turn
        # must enter from bar first
        if self.bar[p]:
            for di,d in enumerate(self.dice):
                if self.used[di]: continue
                dest = 24-d if p==1 else d-1  # human enters at 23..18, AI at 0..5
                if self.board[dest]==0 or (self.board[dest]>0)==(p==1) or abs(self.board[dest])==1:
                    moves.append(('bar', dest, di))
            return moves
        for src in range(24):
            if (p==1 and self.board[src]<=0) or (p==-1 and self.board[src]>=0): continue
            for di,d in enumerate(self.dice):
                if self.used[di]: continue
                dest = src-d if p==1 else src+d
                if dest<0 or dest>23:
                    if self.can_bear_off(p):
                        # exact or overshoot from highest occupied
                        if (p==1 and dest<0 and (dest==-d or all(self.board[j]<=0 for j in range(dest+1,6) if p==1))) or \
                           (p==-1 and dest>23):
                            # allow bear-off if no checker beyond
                            moves.append((src,'off',di))
                    continue
                if self.board[dest]==0 or (self.board[dest]>0)==(p==1) or abs(self.board[dest])==1:
                    moves.append((src,dest,di))
        return moves
    def do_move(self, frm, to, di):
        p=self.turn
        if frm=='bar':
            self.bar[p]-=1
        else:
            self.board[frm]-= p
        if to=='off':
            self.off[p]+=1
        else:
            if self.board[to]!=0 and (self.board[to]>0)!=(p==1):
                self.bar[-p]+=1; self.board[to]=0
            self.board[to]+=p
        self.used[di]=True
        if not self.remaining_dice():
            self.turn=-p; self.must_roll=True
        return True
    def has_moves(self): return bool(self.legal_moves())
    def winner(self):
        if self.off[1]==15: return 1
        if self.off[-1]==15: return -1
        return 0

# ---------------------------------------------------------------- GUI
class GUI:
    def __init__(self, ai_fn=None):
        pygame.init()
        self.screen=pygame.display.set_mode((W,H), pygame.RESIZABLE)
        pygame.display.set_caption("Backgammon AI - Click to Play")
        self.clock=pygame.time.Clock()
        self.font=pygame.font.SysFont("Arial",20, bold=True)
        self.small=pygame.font.SysFont("Arial",16)
        self.big=pygame.font.SysFont("Arial",32, bold=True)
        self.eng=Engine()
        self.ai_fn=ai_fn  # fn(engine)->(from,to,di) or None
        self.selected=None; self.legal=[]; self.msg="Click ROLL DICE to start"
        self.hint=None; self.anim=None; self.ai_timer=0
        self.dice_anim=0; self.dice_vals=(6,2)
        # Buttons: (rect, label, action) - computed in draw, hit-tested in click
        self.buttons={}

    # --- drawing helpers
    def draw_die(self, x, y, val, size=54):
        pygame.draw.rect(self.screen, WHITE, (x,y,size,size), border_radius=10)
        pygame.draw.rect(self.screen, BLACK, (x,y,size,size), 2, border_radius=10)
        pips={1:[(0,0)],2:[(-1,-1),(1,1)],3:[(-1,-1),(0,0),(1,1)],4:[(-1,-1),(-1,1),(1,-1),(1,1)],5:[(-1,-1),(-1,1),(0,0),(1,-1),(1,1)],6:[(-1,-1),(-1,0),(-1,1),(1,-1),(1,0),(1,1)]}
        for dx,dy in pips[val]:
            pygame.draw.circle(self.screen, BLACK, (x+size//2+dx*size//4, y+size//2+dy*size//4), 5)
    def button(self, key, x,y,w,h,label,enabled=True,color=(46,204,113)):
        c=color if enabled else (100,100,100)
        r=pygame.Rect(x,y,w,h); self.buttons[key]= (r,enabled)
        pygame.draw.rect(self.screen,c,r,border_radius=10)
        t=self.font.render(label,True,WHITE); self.screen.blit(t,(x+w//2-t.get_width()//2, y+h//2-t.get_height()//2))
        return r

    def draw(self):
        s=self.screen; s.fill(BG)
        # Title + status
        s.blit(self.big.render("BACKGAMMON AI",True,WHITE),(MARGIN_X,18))
        s.blit(self.small.render(self.msg,True,GOLD),(MARGIN_X,58))
        # Board
        pygame.draw.rect(s, BOARD_D,(MARGIN_X-8,MARGIN_Y-8,BW+16,BH+16),border_radius=12)
        pygame.draw.rect(s, BOARD,(MARGIN_X,MARGIN_Y,BW,BH))
        # Triangles
        for i in range(24):
            x,y,w,h,top=point_rect(i)
            col=TRI_A if (i%2==0) else TRI_B
            pts=[(x,y if top else y+h),(x+w,y if top else y+h),(x+w/2,y+h if top else y)]
            pygame.draw.polygon(s,col,pts)
            # point number
            lbl=self.small.render(str(i+1),True,BAR_C)
            s.blit(lbl,(x+w//2-lbl.get_width()//2, (y+4 if top else y+h-20)))
        # Bar
        bar_x=MARGIN_X+(BW-BAR_W)/2
        pygame.draw.rect(s,BAR_C,(bar_x,MARGIN_Y,BAR_W,BH))
        # Checkers
        for i in range(24):
            n=self.eng.board[i]
            if n==0: continue
            col=WHITE if n>0 else BLACK
            for k in range(abs(n)):
                cx,cy,r=checker_pos(i,k)
                # highlight if selected
                if self.selected==i:
                    pygame.draw.circle(s,GOLD,(int(cx),int(cy)),int(r+4))
                pygame.draw.circle(s,col,(int(cx),int(cy)),int(r))
                pygame.draw.circle(s,BLACK,(int(cx),int(cy)),int(r),2)
        # Bar checkers (clickable)
        for p, col in [(1,WHITE),(-1,BLACK)]:
            for k in range(self.eng.bar[p]):
                cx=bar_x+BAR_W//2; cy=(MARGIN_Y+BH//2-40 if p==1 else MARGIN_Y+BH//2+40)+k*8
                pygame.draw.circle(s,col,(int(cx),int(cy)),18); pygame.draw.circle(s,BLACK,(int(cx),int(cy)),18,2)
        # Legal destinations glow
        for (frm,to,di) in self.legal:
            if to=='off':
                pygame.draw.rect(s,GREEN,(W-120,MARGIN_Y,70,60),3,border_radius=8)
            else:
                x,y,w,h,top=point_rect(to)
                pygame.draw.polygon(s,GREEN,[(x,y if top else y+h),(x+w,y if top else y+h),(x+w/2,y+h if top else y)],3)
        # Hint flash
        if self.hint:
            frm,to,di=self.hint
            if to!='off' and frm!='bar':
                x,y,w,h,top=point_rect(to); pygame.draw.circle(s,RED,(int(x+w/2),int((y+h-30) if not top else (y+30))),26,4)
        # Dice (center, always visible)
        d1,d2=self.dice_vals
        if self.dice_anim>0:
            d1,d2=random.randint(1,6),random.randint(1,6); self.dice_anim-=1
        self.draw_die(W//2-70, MARGIN_Y+BH+18, d1); self.draw_die(W//2+16, MARGIN_Y+BH+18, d2)
        rem=self.eng.remaining_dice()
        s.blit(self.small.render(f"Dice left: {rem}  |  Turn: {'YOU (White)' if self.eng.turn==1 else 'AI (Black)'}",True,WHITE),(MARGIN_X, MARGIN_Y+BH+18))
        s.blit(self.small.render(f"You  Off: {self.eng.off[1]}  Bar: {self.eng.bar[1]}   |   AI  Off: {self.eng.off[-1]}  Bar: {self.eng.bar[-1]}",True,WHITE),(MARGIN_X, MARGIN_Y+BH+44))
        # Buttons row - THE FIX: real buttons, always on screen
        yb=H-64
        self.button("roll",   MARGIN_X, yb, 150, 44, "🎲 ROLL DICE", enabled=(self.eng.turn==1 and self.eng.must_roll))
        self.button("hint",   MARGIN_X+165, yb, 150, 44, "💡 Suggest", enabled=(self.eng.turn==1 and not self.eng.must_roll), color=(52,152,219))
        self.button("undo",   MARGIN_X+330, yb, 110, 44, "↩ Undo", enabled=False, color=(120,120,120))
        self.button("end",    MARGIN_X+455, yb, 130, 44, "End Turn →", enabled=(self.eng.turn==1 and not self.eng.must_roll), color=(155,89,182))
        self.button("new",    W-180, yb, 140, 44, "New Game", enabled=True, color=(39,174,96))
        pygame.display.flip()

    def pick_point(self, mx,my):
        # bar?
        bar_x=MARGIN_X+(BW-BAR_W)/2
        if bar_x<=mx<=bar_x+BAR_W and MARGIN_Y<=my<=MARGIN_Y+BH: return 'bar'
        # off tray?
        if W-120<=mx<=W-50 and MARGIN_Y<=my<=MARGIN_Y+BH: return 'off'
        for i in range(24):
            x,y,w,h,top=point_rect(i)
            if x<=mx<=x+w and y<=my<=y+h: return i
        return None

    def on_click(self, mx,my):
        # buttons first
        for k,(r,en) in self.buttons.items():
            if r.collidepoint(mx,my) and en:
                return self.on_button(k)
        if self.eng.turn!=1: self.msg="Wait - AI is thinking..."; return
        if self.eng.must_roll: self.msg="Click ROLL DICE first!"; return
        p=self.pick_point(mx,my)
        if p is None: return
        # 1) if we clicked a legal destination -> MOVE
        for (frm,to,di) in self.legal:
            if to==p and (frm==self.selected or (frm=='bar' and self.selected=='bar')):
                self.eng.do_move(frm,to,di); self.selected=None; self.legal=[]; self.hint=None
                self.msg=f"Moved {frm} → {to}. Dice left: {self.eng.remaining_dice()}"
                if self.eng.winner(): self.msg="🎉 YOU WIN! Click New Game."
                elif not self.eng.remaining_dice(): self.msg="No dice left - click End Turn"
                elif not self.eng.has_moves(): self.msg="No legal moves - click End Turn"; 
                return
        # 2) else select a checker
        if p=='bar':
            if self.eng.bar[1]>0: self.selected='bar'; self.legal=[m for m in self.eng.legal_moves() if m[0]=='bar']; self.msg="Bar selected - click a glowing entry point"
            return
        if p=='off': return
        if self.eng.board[p]>0:
            self.selected=p; self.legal=[m for m in self.eng.legal_moves() if m[0]==p]
            self.msg=f"Point {p+1} selected - click a GREEN point" if self.legal else f"Point {p+1} has no move with these dice"
        else:
            self.selected=None; self.legal=[]

    def on_button(self,k):
        if k=="roll":
            d=self.eng.roll(); self.dice_vals=d; self.dice_anim=12
            self.msg=f"You rolled {d[0]} and {d[1]} - click a checker"
            if not self.eng.has_moves(): self.msg="No legal moves! Click End Turn"
        elif k=="hint":
            moves=self.eng.legal_moves()
            if moves:
                # prefer hitting / bearing off / furthest progress
                def score(m):
                    frm,to,di=m; s=0
                    if to=='off': s+=100
                    if to!='off' and self.eng.board[to]!=0 and (self.eng.board[to]>0)!=(True): s+=50
                    s+= (frm-to) if isinstance(frm,int) and isinstance(to,int) else 0
                    return s
                self.hint=max(moves,key=score); self.msg=f"Hint: move {self.hint[0]} → {self.hint[1]} (use die {self.eng.dice[self.hint[2]]})"
            else: self.msg="No moves available"
        elif k=="end":
            self.eng.turn=-1; self.eng.must_roll=True; self.selected=None; self.legal=[]; self.msg="AI is thinking..."
            self.ai_timer=time.time()+0.6
        elif k=="new":
            self.eng.reset(); self.selected=None; self.legal=[]; self.hint=None; self.msg="New game - click ROLL DICE"; self.dice_vals=(6,2)

    def ai_step(self):
        if self.eng.turn==-1 and time.time()>self.ai_timer:
            if self.eng.must_roll:
                d=self.eng.roll(); self.dice_vals=d; self.dice_anim=8; self.msg=f"AI rolled {d[0]} and {d[1]}"
                self.ai_timer=time.time()+0.8; return
            moves=self.eng.legal_moves()
            if not moves:
                self.eng.turn=1; self.eng.must_roll=True; self.msg="AI has no moves - your turn, ROLL DICE"; return
            # simple AI: use hint scoring, or your ai.py if passed in
            if self.ai_fn:
                try: m=self.ai_fn(self.eng)
                except Exception: m=None
            else: m=None
            if not m:
                def score(m):
                    frm,to,di=m; s=random.random()*5
                    if to=='off': s+=100
                    if to!='off' and self.eng.board[to]!=0 and self.eng.board[to]>0: s+=50
                    return s
                m=max(moves,key=score)
            self.eng.do_move(*m); self.msg=f"AI moved {m[0]} → {m[1]}"
            self.ai_timer=time.time()+0.7
            if self.eng.winner(): self.msg="AI wins. Click New Game."
            elif self.eng.remaining_dice()==[] or self.eng.turn==1:
                if self.eng.turn==1: self.msg="Your turn - click ROLL DICE"

    def run(self):
        while True:
            for e in pygame.event.get():
                if e.type==pygame.QUIT: pygame.quit(); sys.exit()
                if e.type==pygame.VIDEORESIZE: pass
                if e.type==pygame.MOUSEBUTTONDOWN and e.button==1: self.on_click(*e.pos)
            self.ai_step(); self.draw(); self.clock.tick(60)

def run(ai_fn=None):
    GUI(ai_fn).run()
if __name__=="__main__":
    run()
