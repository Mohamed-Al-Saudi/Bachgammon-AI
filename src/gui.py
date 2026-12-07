"""
BACKGAMMON - REAL BOARD v2 - replace src/gui.py with this file
Layout:  [ BOARD (left, 900px) ]  [ SIDE PANEL (right, 320px) ]
Nothing overlaps. Dice live in the panel, not on the buttons.
Points:  1-6 bottom-right -> 7-12 bottom-left -> 13-18 top-left -> 19-24 top-right
White (YOU) moves 24 -> 1, bears off from 1-6. Black (AI) moves 1 -> 24.
"""
import pygame, random, sys, time

W, H = 1240, 800
# --- colours: real felt / wood look
BG       = (18, 14, 20)
WOOD     = (101, 58, 28)
WOOD_L   = (142, 88, 48)
FELT     = (196, 152, 96)
TRI_DARK = (148, 52, 42)
TRI_LIGHT= (238, 210, 165)
BAR_C    = (62, 36, 20)
WHITE    = (248, 244, 236)
BLACK    = (28, 24, 28)
GOLD     = (255, 196, 60)
GREEN    = (46, 204, 113)
GREEN_D  = (30, 160, 85)
BLUE     = (52, 152, 219)
PURPLE   = (142, 68, 173)
GREY     = (120, 115, 120)
PANEL    = (32, 26, 34)
PANEL2   = (44, 36, 48)

# Board geometry - ONE source of truth
BX, BY = 24, 70          # board top-left
BW, BH = 880, 620        # board size
BAR_W  = 56
TRI_H  = 260
PW     = (BW - BAR_W) / 12  # point width
PR     = 23                  # checker radius

def point_xy(point):
    """point 1..24 -> (x, y_top, is_top). 1=bottom-right, 24=top-right."""
    assert 1 <= point <= 24
    if point <= 6:      # bottom-right: 1 far right, 6 near bar
        col = 6 - point          # 0..5 left-to-right? 1 -> col 5 (far right)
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
        cy = BY + 22 + idx*(PR*2+3)
        # if stack overflows, compress
        if cy > BY + TRI_H: cy = BY + TRI_H - 8
    else:
        cy = BY + BH - 22 - idx*(PR*2+3)
        if cy < BY + BH - TRI_H: cy = BY + BH - TRI_H + 8
    return cx, cy

# ---------------------------------------------------------------- ENGINE (correct rules)
class Engine:
    def __init__(self): self.reset()
    def reset(self):
        self.board=[0]*24
        # point numbers 1..24 -> index point-1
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
                        # exact, or overshoot only if no checker behind it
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

# ---------------------------------------------------------------- GUI
class GUI:
    def __init__(self, ai_fn=None):
        pygame.init()
        self.screen=pygame.display.set_mode((W,H))
        pygame.display.set_caption("Backgammon AI")
        self.clock=pygame.time.Clock()
        self.f_title=pygame.font.SysFont("Arial",34, bold=True)
        self.f=pygame.font.SysFont("Arial",20, bold=True)
        self.f_small=pygame.font.SysFont("Arial",15)
        self.f_big=pygame.font.SysFont("Arial",26, bold=True)
        self.eng=Engine(); self.ai_fn=ai_fn
        self.selected=None; self.legal=[]; self.hint=None
        self.msg="Welcome! Click ROLL DICE."
        self.dice_vals=(6,2); self.dice_anim=0
        self.ai_timer=0; self.buttons={}
        self.history=[]  # (src, dst) for undo visual only
        self.snapshots=[]

    # --- helpers
    def die(self, x,y,val,size=58):
        pygame.draw.rect(self.screen, WHITE, (x,y,size,size), border_radius=12)
        pygame.draw.rect(self.screen, (200,200,200), (x,y,size,size), 2, border_radius=12)
        pips={1:[(0,0)],2:[(-1,-1),(1,1)],3:[(-1,-1),(0,0),(1,1)],4:[(-1,-1),(-1,1),(1,-1),(1,1)],5:[(-1,-1),(-1,1),(0,0),(1,-1),(1,1)],6:[(-1,-1),(-1,0),(-1,1),(1,-1),(1,0),(1,1)]}
        for dx,dy in pips[val]:
            pygame.draw.circle(self.screen, BLACK, (int(x+size/2+dx*size/4), int(y+size/2+dy*size/4)), 6)
    def btn(self, key, x,y,w,h,label, enabled=True, color=GREEN_D):
        c=color if enabled else (90,85,90)
        r=pygame.Rect(x,y,w,h); self.buttons[key]=(r,enabled)
        pygame.draw.rect(self.screen, c, r, border_radius=12)
        t=self.f.render(label,True,WHITE)
        self.screen.blit(t,(x+w//2-t.get_width()//2, y+h//2-t.get_height()//2))
        return r
    def panel_box(self, x,y,w,h):
        pygame.draw.rect(self.screen, PANEL2, (x,y,w,h), border_radius=14)

    def draw(self):
        s=self.screen; s.fill(BG)
        # Title
        s.blit(self.f_title.render("BACKGAMMON",True,WHITE),(BX,16))
        s.blit(self.f_small.render("Human (White)  vs  AI (Black)  •  Click a checker, then a glowing point",True,GREY),(BX,52))
        # ---- BOARD FRAME
        pygame.draw.rect(s, WOOD, (BX-10,BY-10,BW+20,BH+20), border_radius=16)
        pygame.draw.rect(s, FELT, (BX,BY,BW,BH))
        # Triangles - draw once, correct direction
        for pt in range(1,25):
            x, y_edge, is_top = point_xy(pt)
            dark = (pt % 2 == 1) if pt<=12 else (pt % 2 == 0)
            # alternate so neighbours differ: use point parity with quadrant flip
            col = TRI_DARK if ((pt-1)%2==0) else TRI_LIGHT
            if is_top:
                pts=[(x,BY),(x+PW,BY),(x+PW/2,BY+TRI_H)]
            else:
                pts=[(x,BY+BH),(x+PW,BY+BH),(x+PW/2,BY+BH-TRI_H)]
            pygame.draw.polygon(s,col,pts)
            # point number at tip end (outside triangle)
            lbl=self.f_small.render(str(pt),True,(90,60,30))
            if is_top: s.blit(lbl,(x+PW/2-lbl.get_width()/2, BY+6))
            else: s.blit(lbl,(x+PW/2-lbl.get_width()/2, BY+BH-22))
        # Bar
        bar_x = BX + (BW-BAR_W)/2
        pygame.draw.rect(s, BAR_C, (bar_x,BY,BAR_W,BH))
        s.blit(self.f_small.render("BAR",True,WHITE),(bar_x+10, BY+BH//2-10))
        # Legal destinations - GREEN outline on triangle + dot
        for (frm,to,di) in self.legal:
            if to=='off':
                pygame.draw.rect(s,GREEN,(BX+BW+14, BY+BH-90, 60, 60),4,border_radius=10)
            else:
                x,_,is_top=point_xy(to)
                if is_top: pts=[(x,BY),(x+PW,BY),(x+PW/2,BY+TRI_H)]
                else: pts=[(x,BY+BH),(x+PW,BY+BH),(x+PW/2,BY+BH-TRI_H)]
                pygame.draw.polygon(s,GREEN,pts,4)
                pygame.draw.circle(s,GREEN,(int(x+PW/2), int(BY+TRI_H+18 if is_top else BY+BH-TRI_H-18)),10)
        # Checkers
        for pt in range(1,25):
            n=self.eng.board[pt-1]
            if n==0: continue
            col=WHITE if n>0 else BLACK
            for k in range(abs(n)):
                cx,cy=checker_xy(pt,k)
                if self.selected==pt:
                    pygame.draw.circle(s,GOLD,(int(cx),int(cy)),PR+5)
                pygame.draw.circle(s,col,(int(cx),int(cy)),PR)
                pygame.draw.circle(s,(60,60,60),(int(cx),int(cy)),PR,2)
                # pip in middle so white/black are distinct
                pygame.draw.circle(s,(200,200,200) if n<0 else (80,80,80),(int(cx),int(cy)),4)
        # Bar checkers
        for p in (1,-1):
            for k in range(self.eng.bar[p]):
                cx=bar_x+BAR_W//2
                cy=(BY+BH//2-70 if p==1 else BY+BH//2+70)+k*10
                col=WHITE if p==1 else BLACK
                pygame.draw.circle(s,col,(int(cx),int(cy)),PR); pygame.draw.circle(s,(60,60,60),(int(cx),int(cy)),PR,2)
        # Bear-off trays - RIGHT of board, inside board frame area? Draw as two boxes below board
        # Off counts drawn in side panel instead (see below), plus small trays on board edge:
        # ---- SIDE PANEL
        PX=BX+BW+24; PW2=W-PX-24; PY=BY
        pygame.draw.rect(s,PANEL,(PX-12,PY-12,PW2+24,BH+24),border_radius=16)
        # Turn banner
        turn_txt="YOUR TURN  •  WHITE" if self.eng.turn==1 else "AI TURN  •  BLACK"
        tc=GREEN if self.eng.turn==1 else RED if False else (230,120,60)
        pygame.draw.rect(s, PANEL2, (PX,PY,PW2,54), border_radius=12)
        t=self.f.render(turn_txt,True,tc); s.blit(t,(PX+12,PY+15))
        # Message
        s.blit(self.f_small.render(self.msg,True,WHITE),(PX,PY+66))
        # Dice box
        self.panel_box(PX,PY+96,PW2,110)
        s.blit(self.f_small.render("DICE",True,GREY),(PX+12,PY+104))
        d1,d2=self.dice_vals
        if self.dice_anim>0:
            d1,d2=random.randint(1,6),random.randint(1,6); self.dice_anim-=1
        self.die(PX+24,PY+128,d1); self.die(PX+110,PY+128,d2)
        rem=self.eng.remaining()
        s.blit(self.f_small.render(f"Left to play: {rem if rem else '—'}",True,WHITE),(PX+182,PY+148))
        # Score / off
        self.panel_box(PX,PY+220,PW2,110)
        s.blit(self.f_small.render("BORNE OFF",True,GREY),(PX+12,PY+228))
        s.blit(self.f.render(f"You  {self.eng.off[1]} / 15",True,WHITE),(PX+12,PY+252))
        s.blit(self.f.render(f"AI    {self.eng.off[-1]} / 15",True,(200,200,200)),(PX+12,PY+282))
        # Bar in panel too
        s.blit(self.f_small.render(f"On bar — You: {self.eng.bar[1]}   AI: {self.eng.bar[-1]}",True,GOLD),(PX+12,PY+312))
        # Buttons - stacked, full width, NEVER under dice
        by=PY+350
        self.btn("roll", PX, by, PW2, 52, "🎲  ROLL DICE", enabled=(self.eng.turn==1 and self.eng.must_roll), color=GREEN_D)
        self.btn("hint", PX, by+64, PW2, 48, "💡  Suggest Move", enabled=(self.eng.turn==1 and not self.eng.must_roll), color=BLUE)
        self.btn("end",  PX, by+124, PW2, 48, "End Turn  →", enabled=(self.eng.turn==1 and not self.eng.must_roll), color=PURPLE)
        self.btn("new",  PX, by+184, PW2, 48, "↻  New Game", enabled=True, color=(70,70,75))
        # Hint text
        if self.hint:
            s.blit(self.f_small.render(f"Hint: {self.hint[0]} → {self.hint[1]}",True,GOLD),(PX, by+244))
        s.blit(self.f_small.render("How to play: Roll → click a checker",True,GREY),(PX, by+268))
        s.blit(self.f_small.render("→ click a GREEN point → End Turn",True,GREY),(PX, by+288))
        pygame.display.flip()

    def pick(self,mx,my):
        # BAR first - it is between the two halves
        bar_x=BX+(BW-BAR_W)/2
        if bar_x<=mx<=bar_x+BAR_W and BY<=my<=BY+BH: return 'bar'
        if not (BX<=mx<=BX+BW and BY<=my<=BY+BH): return None
        # FIX: top and bottom points share the same X column (mirrored).
        # Must split by Y, otherwise clicking top 21 returns bottom 4.
        is_top = my < BY + BH/2
        candidates = range(13,25) if is_top else range(1,13)
        for pt in candidates:
            x,_,_ = point_xy(pt)
            if x<=mx<=x+PW: return pt
        return None

    def on_click(self,mx,my):
        for k,(r,en) in self.buttons.items():
            if r.collidepoint(mx,my) and en: return self.on_button(k)
        if self.eng.turn!=1: self.msg="Wait — AI is thinking..."; return
        if self.eng.must_roll: self.msg="Click ROLL DICE first!"; return
        p=self.pick(mx,my)
        if p is None: return
        # move?
        for (frm,to,di) in list(self.legal):
            if to==p and (frm==self.selected or (frm=='bar' and self.selected=='bar')):
                self.snapshots.append((list(self.eng.board), dict(self.eng.bar), dict(self.eng.off), self.eng.turn, list(self.eng.dice), list(self.eng.used)))
                self.eng.do_move(frm,to,di); self.selected=None; self.legal=[]; self.hint=None
                self.msg=f"Moved {frm} → {to}.  Dice left: {self.eng.remaining()}"
                if self.eng.winner(): self.msg="🎉 YOU WIN! Click New Game."
                elif not self.eng.remaining(): self.msg="No dice left — click End Turn"
                elif not self.eng.legal_moves(): self.msg="No legal moves — click End Turn"
                return
        if p=='bar':
            if self.eng.bar[1]>0:
                self.selected='bar'; self.legal=[m for m in self.eng.legal_moves() if m[0]=='bar']; self.msg="Bar selected — click a glowing entry point"
            return
        if self.eng.board[p-1]>0:
            self.selected=p; self.legal=[m for m in self.eng.legal_moves() if m[0]==p]
            self.msg=f"Point {p} selected — click a GREEN point" if self.legal else f"Point {p} has no move with these dice"
        else:
            self.selected=None; self.legal=[]

    def on_button(self,k):
        if k=="roll":
            d=self.eng.roll(); self.dice_vals=d; self.dice_anim=14
            self.snapshots.clear()
            self.msg=f"You rolled {d[0]} and {d[1]} — click a checker"
            if not self.eng.legal_moves(): self.msg="No legal moves! Click End Turn"
        elif k=="hint":
            moves=self.eng.legal_moves()
            if moves:
                def score(m):
                    frm,to,di=m; s=0
                    if to=='off': s+=100
                    if to!='off' and isinstance(to,int) and self.eng.board[to-1]!=0 and self.eng.board[to-1]<0: s+=50
                    if isinstance(frm,int) and isinstance(to,int): s+=abs(frm-to)
                    return s
                self.hint=max(moves,key=score); self.msg=f"Hint: move {self.hint[0]} → {self.hint[1]}"
            else: self.msg="No moves available"
        elif k=="end":
            self.eng.turn=-1; self.eng.must_roll=True; self.selected=None; self.legal=[]; self.msg="AI is thinking..."
            self.ai_timer=time.time()+0.6
        elif k=="new":
            self.eng.reset(); self.selected=None; self.legal=[]; self.hint=None; self.msg="New game — click ROLL DICE"; self.dice_vals=(6,2)

    def ai_step(self):
        if self.eng.turn!=-1 or time.time()<self.ai_timer: return
        if self.eng.must_roll:
            d=self.eng.roll(); self.dice_vals=d; self.dice_anim=10; self.msg=f"AI rolled {d[0]} and {d[1]}"; self.ai_timer=time.time()+0.8; return
        moves=self.eng.legal_moves()
        if not moves:
            self.eng.turn=1; self.eng.must_roll=True; self.msg="AI has no moves — your turn, ROLL DICE"; return
        m=None
        if self.ai_fn:
            try: m=self.ai_fn(self.eng)
            except Exception: m=None
        if not m:
            def score(m):
                frm,to,di=m; s=random.random()*5
                if to=='off': s+=100
                if to!='off' and isinstance(to,int) and self.eng.board[to-1]>0: s+=50
                return s
            m=max(moves,key=score)
        if m not in moves: m=moves[0]
        self.eng.do_move(*m); self.msg=f"AI moved {m[0]} → {m[1]}"; self.ai_timer=time.time()+0.7
        if self.eng.winner(): self.msg="AI wins. Click New Game."
        elif self.eng.turn==1: self.msg="Your turn — click ROLL DICE"

    def run(self):
        while True:
            for e in pygame.event.get():
                if e.type==pygame.QUIT: pygame.quit(); sys.exit()
                if e.type==pygame.MOUSEBUTTONDOWN and e.button==1: self.on_click(*e.pos)
            self.ai_step(); self.draw(); self.clock.tick(60)

def run(ai_fn=None): GUI(ai_fn).run()
BackgammonGUI=GUI; BackgammonGui=GUI
if __name__=="__main__": run()
