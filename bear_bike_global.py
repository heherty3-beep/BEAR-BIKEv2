import pygame
import random
import math
import json
import os
import sys

# BEAR BIKE: GLOBAL CHAOS EDITION
# Install: py -m pip install pygame
# Run: py bear_bike_global.py

pygame.init()
pygame.display.set_caption("BEAR BIKE: GLOBAL CHAOS EDITION")
W, H = 1200, 720
screen = pygame.display.set_mode((W, H))
clock = pygame.time.Clock()
pygame.display.set_icon(pygame.Surface((32, 32)))
F = pygame.font.SysFont("arial", 22, bold=True)
S = pygame.font.SysFont("arial", 16, bold=True)
M = pygame.font.SysFont("arial", 32, bold=True)
L = pygame.font.SysFont("arial", 58, bold=True)
SAVE = "bear_bike_global_save.json"
LANES = [420, 600, 780]
ROAD_TOP = 250

WHITE=(245,247,255); MUTED=(166,180,205); GOLD=(255,205,65)
RED=(244,76,80); CYAN=(75,220,245); GREEN=(95,225,140)
DARK=(12,17,31); PANEL=(25,35,57)

MAPS = {
    "Город Хаоса": ((15,24,46),(48,53,68),(35,52,80),(100,190,255)),
    "Ракетная Пустыня": ((68,39,27),(104,75,49),(137,91,49),(255,170,75)),
    "Зомби-Лес": ((10,39,31),(40,62,49),(28,82,52),(105,220,120)),
    "Ледяная Трасса": ((16,48,75),(65,91,115),(43,93,128),(125,225,255)),
    "Адская Магистраль": ((48,13,22),(77,39,43),(105,32,35),(255,90,65)),
    "Секретная Трасса 777": ((31,15,62),(61,42,90),(95,48,132),(220,145,255)),
}
BIKES = {
    "Common": ((75,180,255),0,"Common"),
    "Chair Bike": ((185,155,105),1200,"Rare"),
    "Brainrot Bike": ((120,230,90),2200,"Epic"),
    "Ice Bike": ((100,220,255),2800,"Epic"),
    "Gold Bike": ((255,195,45),4500,"Legendary"),
    "Galaxy Bike": ((175,105,255),6500,"Mythic"),
    "Blood Bike": ((225,55,80),8000,"Mythic"),
    "777 Bike": ((255,225,75),7777,"Secret"),
}
PARTS = {"Руль":25,"Колёса":25,"Рама":25,"Педали":25,"Турбо":25,"Прыжок":25,"Пистолет":30}
PART_KEYS = {"Руль":"handlebar","Колёса":"wheels","Рама":"frame","Педали":"pedals","Турбо":"turbo","Прыжок":"jump","Пистолет":"gun"}

def fresh_save():
    return {"coins":0,"parts":{v:1 for v in PART_KEYS.values()},"wins":0,"kills":0,
            "jackpots":0,"boss_wins":0,"distance":0,"best_time":None,"bike":"Common",
            "owned":["Common"],"map":"Город Хаоса","runs":0}

def load_save():
    d=fresh_save()
    try:
        with open(SAVE,"r",encoding="utf-8") as f: old=json.load(f)
        for k,v in d.items():
            if k not in old: old[k]=v
        for k,v in d["parts"].items(): old["parts"].setdefault(k,v)
        return old
    except Exception: return d

data=load_save()
def save():
    with open(SAVE,"w",encoding="utf-8") as f: json.dump(data,f,ensure_ascii=False,indent=2)

def draw_text(s,x,y,color=WHITE,font=F,center=False):
    surf=font.render(str(s),True,color); r=surf.get_rect()
    r.center=(x,y) if center else (x+ r.width//2,y+r.height//2)
    if not center: r.topleft=(x,y)
    screen.blit(surf,r)

def panel(rect, fill=PANEL, border=(75,100,140), radius=18):
    pygame.draw.rect(screen,fill,rect,border_radius=radius)
    pygame.draw.rect(screen,border,rect,2,border_radius=radius)

def button(label,rect,active=False):
    panel(rect,(47,75,105) if active else (30,44,68),CYAN if active else (82,111,145),12)
    draw_text(label,rect.centerx,rect.centery,WHITE,S,True)

def bike_color():
    return BIKES.get(data["bike"],BIKES["Common"])[0]

def draw_bear(x,y,jump=0,color=None,scale=1):
    c=color or bike_color()
    # bike
    r=int(24*scale)
    pygame.draw.circle(screen,(15,18,24),(int(x-36*scale),int(y+20*scale)),r,5)
    pygame.draw.circle(screen,(15,18,24),(int(x+37*scale),int(y+20*scale)),r,5)
    pygame.draw.line(screen,c,(x-36*scale,y+20*scale),(x,y-3*scale),5)
    pygame.draw.line(screen,c,(x,y-3*scale),(x+37*scale,y+20*scale),5)
    pygame.draw.line(screen,c,(x-36*scale,y+20*scale),(x+37*scale,y+20*scale),4)
    pygame.draw.line(screen,c,(x-8*scale,y-7*scale),(x+7*scale,y-7*scale),5)
    by=y-jump
    # bear body and head
    pygame.draw.ellipse(screen,(128,80,48),(x-25*scale,by-57*scale,50*scale,47*scale))
    pygame.draw.circle(screen,(153,102,62),(int(x),int(by-72*scale)),int(25*scale))
    pygame.draw.circle(screen,(153,102,62),(int(x-18*scale),int(by-91*scale)),int(10*scale))
    pygame.draw.circle(screen,(153,102,62),(int(x+18*scale),int(by-91*scale)),int(10*scale))
    pygame.draw.circle(screen,(20,18,18),(int(x-8*scale),int(by-75*scale)),max(2,int(3*scale)))
    pygame.draw.circle(screen,(20,18,18),(int(x+8*scale),int(by-75*scale)),max(2,int(3*scale)))
    pygame.draw.ellipse(screen,(35,22,18),(x-8*scale,by-65*scale,16*scale,10*scale))

def background(t, map_name=None, shake=0):
    name=map_name or data["map"]; sky,road,build,accent=MAPS.get(name,MAPS["Город Хаоса"])
    screen.fill(sky)
    # stars / skyline
    for i in range(34):
        sx=(i*47-int(t*0.25))%W
        sy=22+(i*61)%195
        pygame.draw.circle(screen,(*accent,), (sx,sy),1+(i%3==0))
    for i in range(19):
        x=(i*82-int(t*1.1))%W
        bh=55+(i*31)%120
        pygame.draw.rect(screen,build,(x,ROAD_TOP-bh,58,bh))
        for wy in range(ROAD_TOP-bh+12,ROAD_TOP-8,20):
            pygame.draw.rect(screen,(100,130,155),(x+10,wy,7,8))
            pygame.draw.rect(screen,(100,130,155),(x+31,wy,7,8))
    # road
    off=int(t*0.9)%75
    pygame.draw.rect(screen,road,(300,ROAD_TOP,600,H-ROAD_TOP))
    pygame.draw.rect(screen,accent,(290,ROAD_TOP,8,H-ROAD_TOP))
    pygame.draw.rect(screen,accent,(902,ROAD_TOP,8,H-ROAD_TOP))
    for y in range(ROAD_TOP-75+off,H,75):
        pygame.draw.line(screen,(210,215,220),(510,y),(510,y+34),5)
        pygame.draw.line(screen,(210,215,220),(690,y),(690,y+34),5)
    # distant missiles and explosions
    for i in range(5):
        x=(i*283+int(t*(2+i%2)))%(W+120)-60
        y=35+(i*37)%160+math.sin(t/16+i)*9
        pygame.draw.line(screen,(255,115,40),(x-38,y+5),(x-8,y+5),5)
        pygame.draw.polygon(screen,(220,225,235),[(x-10,y-4),(x+15,y+5),(x-10,y+13)])
        if int(t/7+i*3)%23 in (0,1):
            explosion(x+80,y+30,0.65)
    # flying saucer in distance
    u=(t*1.8)%(W+150)-70
    pygame.draw.ellipse(screen,(145,165,190),(u,175,72,22))
    pygame.draw.ellipse(screen,(70,210,230),(u+19,162,34,23))

def explosion(x,y,k=1):
    pygame.draw.circle(screen,(255,90,30),(int(x),int(y)),int(22*k))
    pygame.draw.circle(screen,(255,185,45),(int(x),int(y)),int(13*k))
    pygame.draw.circle(screen,(255,235,130),(int(x),int(y)),int(6*k))

def draw_entity(e):
    x,y=e["x"],e["y"]; kind=e["kind"]
    if kind=="coin":
        pygame.draw.circle(screen,GOLD,(int(x),int(y)),13)
        pygame.draw.circle(screen,(255,245,170),(int(x),int(y)),7,2)
    elif kind in ("med","bigmed"):
        pygame.draw.rect(screen,(235,245,240),(x-14,y-14,28,28),border_radius=5)
        pygame.draw.rect(screen,RED,(x-4,y-10,8,20)); pygame.draw.rect(screen,RED,(x-10,y-4,20,8))
    elif kind=="turbo":
        pygame.draw.polygon(screen,GOLD,[(x,y-18),(x+12,y),(x,y+18),(x-12,y)])
    elif kind=="shield":
        pygame.draw.circle(screen,CYAN,(int(x),int(y)),15,4)
    elif kind=="magnet":
        pygame.draw.arc(screen,(255,100,120),(x-14,y-16,28,32),math.pi,2*math.pi,6)
    elif kind=="bag":
        pygame.draw.ellipse(screen,(190,145,65),(x-14,y-16,28,32))
        draw_text("$",x,y,GOLD,S,True)
    elif kind=="slot":
        pygame.draw.rect(screen,(90,55,145),(x-23,y-20,46,40),border_radius=7)
        draw_text("777",x,y,WHITE,S,True)
    elif kind=="grenade":
        pygame.draw.circle(screen,(65,165,85),(int(x),int(y)),13)
        pygame.draw.rect(screen,GOLD,(x-4,y-18,8,7))
    elif kind in ("zombie","skeleton","brainrot"):
        col={"zombie":(85,185,90),"skeleton":(225,225,205),"brainrot":(210,145,85)}[kind]
        pygame.draw.circle(screen,col,(int(x),int(y-24)),19)
        pygame.draw.rect(screen,col,(x-17,y-8,34,37),border_radius=7)
        if kind=="brainrot": draw_text("BR",x,y-24,BLACK,S,True)
        else:
            pygame.draw.circle(screen,RED if kind=="zombie" else BLACK,(int(x-7),int(y-26)),3)
            pygame.draw.circle(screen,RED if kind=="zombie" else BLACK,(int(x+7),int(y-26)),3)
    elif kind=="train":
        pygame.draw.rect(screen,(180,55,60),(x-65,y-65,130,88),border_radius=12)
        pygame.draw.rect(screen,(55,80,105),(x-45,y-49,34,25))
        pygame.draw.rect(screen,(55,80,105),(x+11,y-49,34,25))
        draw_text("ПОЕЗД",x,y-12,WHITE,S,True)
    elif kind=="rocket":
        pygame.draw.polygon(screen,(220,225,235),[(x,y-25),(x+14,y+10),(x,y+25),(x-14,y+10)])
        pygame.draw.polygon(screen,(255,110,35),[(x-9,y+20),(x,y+43),(x+9,y+20)])
    elif kind=="ufo":
        pygame.draw.ellipse(screen,(160,175,195),(x-38,y-17,76,28))
        pygame.draw.ellipse(screen,(70,220,235),(x-20,y-31,40,25))
    elif kind=="bone":
        pygame.draw.line(screen,(235,230,210),(x-14,y),(x+14,y),7)
        for dx in (-15,15): pygame.draw.circle(screen,(235,230,210),(int(x+dx),int(y)),6)
    elif kind=="boss_zone":
        pygame.draw.ellipse(screen,(245,45,50),(x-42,y-16,84,32),3)
        pygame.draw.circle(screen,(255,85,55),(int(x),int(y)),7)

class Game:
    def __init__(self):
        self.state="menu"; self.menu_i=0; self.t=0
        self.reset_run()
    def reset_run(self):
        self.lane=1; self.y=520; self.jump_v=0; self.grounded=True
        self.hp=100+(data["parts"]["frame"]-1)*8; self.maxhp=self.hp
        self.distance=0; self.elapsed=0; self.run_coins=0; self.kills=0
        self.entities=[]; self.bullets=[]; self.particles=[]
        self.spawn=0.7; self.fire_cd=0; self.turbo=0; self.magnet=0
        self.shield=False; self.slow=0; self.grenades=0
        self.boss=False; self.boss_hp=1000; self.boss_done=False
        self.boss_attack_timer=1.5; self.message=""; self.msg_t=0
        self.slot_cd=0; self.shake=0; self.secret=False
    def say(self,s,d=2.2): self.message=s; self.msg_t=d
    def add_entity(self,kind,lane=None,y=-30):
        lane=random.randrange(3) if lane is None else lane
        self.entities.append({"kind":kind,"lane":lane,"x":LANES[lane],"y":y,
                              "speed":random.randint(205,300),"hit":False})
    def hit(self,amount):
        if self.shield:
            self.shield=False; self.say("ЩИТ ПОГЛОТИЛ АТАКУ!")
        else:
            amount=max(5,amount-data["parts"]["frame"]*2)
            self.hp-=amount; self.shake=10; self.say(f"-{amount} HP!")
            explosion(LANES[self.lane],510,0.8)
    def update(self,dt):
        self.t+=dt*60
        if self.state!="run": return
        self.elapsed+=dt
        wheels=data["parts"]["wheels"]; pedals=data["parts"]["pedals"]
        speed=270+wheels*8+pedals*3
        if self.turbo>0: speed*=1.6
        if self.slow>0: speed*=0.58
        self.distance+=speed*dt
        self.spawn-=dt; self.fire_cd=max(0,self.fire_cd-dt)
        self.turbo=max(0,self.turbo-dt); self.magnet=max(0,self.magnet-dt)
        self.slow=max(0,self.slow-dt); self.slot_cd=max(0,self.slot_cd-dt)
        self.msg_t=max(0,self.msg_t-dt); self.shake=max(0,self.shake-35*dt)
        if self.spawn<=0 and self.distance<18000:
            kind=random.choices(["zombie","skeleton","train","rocket","ufo","brainrot"],
                                [25,18,12,22,8,15])[0]
            self.add_entity(kind)
            self.spawn=random.uniform(.55,1.05)
        # visible collectibles, always spawn on track
        if random.random()<0.035: self.add_entity(random.choices(
            ["coin","med","bigmed","turbo","magnet","shield","bag","slot"],
            [48,8,3,10,8,8,10,2])[0])
        if self.distance>12000 and not self.boss and not self.boss_done:
            self.boss=True; self.say("БОСС: БАБКА РИНАТА! СОБИРАЙ ГРАНАТЫ!",5)
        if self.boss and not self.boss_done:
            self.boss_attack_timer-=dt
            if self.boss_attack_timer<=0:
                target=random.randrange(3)
                self.add_entity("boss_zone",target,-20)
                self.boss_attack_timer=random.uniform(1.0,1.6)
            if random.random()<0.018: self.add_entity("grenade")
        # objects move toward player
        for e in self.entities: e["y"]+=(e["speed"]+speed*.16)*dt
        for b in self.bullets: b["y"]-=720*dt
        self.bullets=[b for b in self.bullets if b["y"]>ROAD_TOP-40]
        # bullet hits
        for b in self.bullets:
            for e in self.entities:
                if not e["hit"] and e["kind"] in ("zombie","skeleton","brainrot") and b["lane"]==e["lane"] and abs(b["y"]-e["y"])<35:
                    e["hit"]=True; self.kills+=1; data["kills"]+=1
                    self.run_coins+=8
                    break
        # collision / pickup
        for e in self.entities[:]:
            if e["lane"]!=self.lane or not (455<e["y"]<555): continue
            k=e["kind"]
            if k=="coin": self.run_coins+=10; self.entities.remove(e)
            elif k=="med": self.hp=min(self.maxhp,self.hp+25); self.entities.remove(e); self.say("+25 HP")
            elif k=="bigmed": self.hp=min(self.maxhp,self.hp+100); self.entities.remove(e); self.say("+100 HP")
            elif k=="turbo": self.turbo=10; self.entities.remove(e); self.say("ТУРБО: 10 СЕКУНД!")
            elif k=="magnet": self.magnet=8; self.entities.remove(e); self.say("МАГНИТ: 8 СЕКУНД!")
            elif k=="shield": self.shield=True; self.entities.remove(e); self.say("ЩИТ АКТИВИРОВАН")
            elif k=="bag":
                prize=random.randint(40,350); self.run_coins+=prize
                self.entities.remove(e); self.say(f"ДЕНЕЖНЫЙ МЕШОК: +{prize}")
            elif k=="slot" and self.slot_cd<=0:
                self.slot_cd=35; self.entities.remove(e)
                result=random.choice(["🍒🍒🍒","🍋🍋🍋","🍇🍇🍇","⭐⭐⭐","💎💎💎","777"])
                if result=="777":
                    self.run_coins+=777; data["jackpots"]+=1; self.secret=True
                    data["map"]="Секретная Трасса 777"; self.say("777 ДЖЕКПОТ! +777 МОНЕТ!",5)
                else: self.run_coins+=random.randint(100,300); self.say(f"СЛОТ {result} — ПРИЗ!")
            elif k=="grenade":
                self.grenades+=1; self.entities.remove(e); self.say("ГРАНАТА СОБРАНА — НАЖМИ G")
            elif k=="brainrot":
                self.slow=4; self.entities.remove(e); self.say("БРЕЙНРОТ ЗАМЕДЛИЛ ВРЕМЯ!")
            elif k=="ufo":
                self.slow=2.5; self.entities.remove(e); self.say("ТАРЕЛКА ПОХИТИЛА ТЕБЯ!")
            elif k=="boss_zone":
                if self.grounded: self.hit(22)
                self.entities.remove(e)
            elif k in ("zombie","skeleton","train","rocket","bone"):
                if not self.grounded and k not in ("train",): continue
                self.hit(38 if k in ("train","rocket") else 17)
                self.entities.remove(e)
        if self.magnet>0:
            # magnet collects nearby coins
            for e in self.entities[:]:
                if e["kind"]=="coin" and abs(e["lane"]-self.lane)<=1 and e["y"]>300:
                    self.run_coins+=10; self.entities.remove(e)
        self.entities=[e for e in self.entities if e["y"]<H+80 and not e["hit"]]
        self.bullets=[b for b in self.bullets if b["y"]>ROAD_TOP-30]
        if self.boss and not self.boss_done and self.distance>12300 and random.random()<.006:
            self.add_entity("grenade")
        if self.hp<=0: self.finish(False)
        elif self.distance>=18000: self.finish(True)
    def fire(self):
        if self.fire_cd>0:return
        self.bullets.append({"lane":self.lane,"x":LANES[self.lane],"y":self.y-80})
        self.fire_cd=max(.13,.48-data["parts"]["gun"]*.012)
    def throw_grenade(self):
        if self.grenades and self.boss and not self.boss_done:
            self.grenades-=1; dmg=random.randint(25,150); self.boss_hp-=dmg
            self.say(f"ГРАНАТА ПОПАЛА! БАБКЕ -{dmg} HP",2.5)
            if self.boss_hp<=0:
                self.boss_done=True; self.boss=False; data["boss_wins"]+=1
                prize=random.randint(500,10000); self.run_coins+=prize
                self.say(f"БАБКА РИНАТА ПОБЕЖДЕНА! +{prize} МОНЕТ",6)
    def finish(self,won):
        data["coins"]+=self.run_coins; data["distance"]+=int(self.distance); data["runs"]+=1
        if won:
            data["wins"]+=1
            if data["best_time"] is None or self.elapsed<data["best_time"]: data["best_time"]=round(self.elapsed,2)
        save(); self.state="result"; self.won=won
    def draw_run(self):
        background(self.t,data["map"],self.shake)
        for e in self.entities: draw_entity(e)
        for b in self.bullets:
            pygame.draw.circle(screen,GOLD,(int(b["x"]),int(b["y"])),7)
            pygame.draw.circle(screen,(255,245,180),(int(b["x"]),int(b["y"])),3)
        jump=max(0,520-self.y)
        draw_bear(LANES[self.lane],self.y,jump,bike_color())
        # HUD panels
        panel((18,15,260,86),(15,22,38),(65,85,115),12)
        pygame.draw.rect(screen,(60,35,45),(31,31,230,18),border_radius=8)
        pygame.draw.rect(screen,RED,(31,31,max(0,230*self.hp/max(1,self.maxhp)),18),border_radius=8)
        draw_text(f"HP {max(0,int(self.hp))}/{self.maxhp}",36,55,WHITE,S)
        draw_text(f"МОНЕТЫ: {self.run_coins}",305,24,GOLD,S)
        draw_text(f"ДИСТАНЦИЯ: {int(self.distance)} / 18000 м",305,51,WHITE,S)
        draw_text(f"ГРАНАТЫ: {self.grenades}   ЩИТ: {'ДА' if self.shield else 'НЕТ'}",850,24,CYAN,S)
        if self.turbo>0: draw_text(f"ТУРБО {self.turbo:.1f}",850,52,GOLD,S)
        if self.boss:
            panel((350,92,500,70),(50,20,28),(180,65,65),12)
            draw_text("БАБКА РИНАТА",600,108,RED,F,True)
            pygame.draw.rect(screen,(75,35,40),(390,137,420,12),border_radius=6)
            pygame.draw.rect(screen,RED,(390,137,420*max(0,self.boss_hp)/1000,12),border_radius=6)
            draw_text(f"{max(0,int(self.boss_hp))}/1000 HP",600,155,WHITE,S,True)
        if self.msg_t>0:
            panel((270,190,660,48),(40,31,39),(160,95,85),10)
            draw_text(self.message,600,214,GOLD,S,True)
        draw_text("A/D или ←/→ дорожки   SPACE прыжок   J стрелять   G граната   ESC пауза",
                  600,690,MUTED,S,True)
    def menu(self):
        background(self.t)
        screen.fill((10,16,30))
        # decorative stars, speed streaks
        for i in range(24):
            x=(i*59+int(self.t*2))%W; y=(i*31)%H
            pygame.draw.circle(screen,(70,100,145),(x,y),1+(i%2))
        draw_text("BEAR BIKE",600,125,GOLD,L,True)
        draw_text("GLOBAL CHAOS EDITION",600,190,CYAN,M,True)
        draw_bear(600,400,int(3+math.sin(self.t/12)*3),bike_color(),1.15)
        panel((390,490,420,175),(22,32,53),(70,100,145))
        items=["ENTER  —  НАЧАТЬ ЗАЕЗД","G  —  ГАРАЖ И ПРОКАЧКА","B  —  ВЕЛОСИПЕДЫ","M  —  ВЫБОР КАРТЫ","T  —  СТАТИСТИКА","ESC  —  ВЫХОД"]
        for i,it in enumerate(items): draw_text(it,600,508+i*26,WHITE,S,True)
        draw_text(f"Монеты: {data['coins']}     Велосипед: {data['bike']}",600,680,GOLD,S,True)
    def garage(self):
        screen.fill((14,22,39)); draw_text("ГАРАЖ МЕДВЕДЯ",600,55,GOLD,L,True)
        draw_text(f"Монеты: {data['coins']}",80,115,GOLD,F)
        draw_bear(850,380,0,bike_color(),1.3)
        draw_text(random.choice(["Кажется, ракеты сегодня злые.","Поезд опять нервный.","Главное не встретить БелАЗ.","777 когда-нибудь выпадет."]),850,500,CYAN,S,True)
        names=list(PARTS)
        for i,n in enumerate(names):
            lvl=data["parts"][PART_KEYS[n]]; cap=PARTS[n]
            r=pygame.Rect(70,175+i*65,520,50)
            panel(r,(34,49,73),(75,105,145),10)
            draw_text(f"{n}: уровень {lvl}/{cap}",90,r.centery,WHITE,F)
            cost=100+lvl*75
            draw_text("MAX" if lvl>=cap else f"Улучшить: {cost} монет",550,r.centery,GOLD if lvl<cap else GREEN,S,True)
        draw_text("Клавиши 1–7 — улучшить деталь   ESC — назад",600,660,MUTED,S,True)
    def shop(self):
        screen.fill((16,23,42)); draw_text("МАГАЗИН ВЕЛОСИПЕДОВ",600,55,GOLD,L,True)
        names=list(BIKES); idx=getattr(self,"bike_idx",0); name=names[idx]
        col,price,rarity=BIKES[name]
        draw_bear(600,350,0,col,1.8)
        draw_text(name,600,485,CYAN,M,True); draw_text(f"Редкость: {rarity}",600,525,WHITE,F,True)
        owned=name in data["owned"]
        draw_text("УЖЕ ОТКРЫТ — ENTER выбрать" if owned else f"Цена: {price} монет — ENTER купить",
                  600,575,GOLD,F,True)
        draw_text("←/→ выбрать   ENTER купить/выбрать   ESC назад",600,650,MUTED,S,True)
    def map_screen(self):
        screen.fill((15,22,40)); names=list(MAPS); idx=getattr(self,"map_idx",0); name=names[idx]
        sky,road,build,accent=MAPS[name]
        draw_text("ВЫБОР КАРТЫ",600,65,GOLD,L,True)
        pygame.draw.rect(screen,sky,(230,170,740,370),border_radius=20)
        pygame.draw.rect(screen,road,(470,170,260,370))
        for y in range(185,530,65): pygame.draw.line(screen,WHITE,(600,y),(600,y+32),5)
        draw_text(name,600,580,CYAN,M,True)
        draw_text("←/→ выбрать   ENTER подтвердить   ESC назад",600,640,MUTED,S,True)
    def stats(self):
        screen.fill((14,22,40)); draw_text("СТАТИСТИКА",600,65,GOLD,L,True)
        rows=[f"Лучшее время: {data['best_time'] if data['best_time'] is not None else '—'} сек",
              f"Победы: {data['wins']}",f"Убийства врагов: {data['kills']}",
              f"Выпадения 777: {data['jackpots']}",f"Победы над боссом: {data['boss_wins']}",
              f"Общий пробег: {data['distance']} м",f"Монет всего: {data['coins']}",f"Всего заездов: {data['runs']}"]
        for i,row in enumerate(rows): draw_text(row,600,180+i*48,WHITE,F,True)
        draw_text("ESC — назад",600,630,CYAN,S,True)
    def result(self):
        screen.fill((13,20,36))
        draw_text("ФИНИШ!" if self.won else "ЗАЕЗД ОКОНЧЕН",600,170,GOLD,L,True)
        draw_text(f"Дистанция: {int(self.distance)} м   Время: {self.elapsed:.1f} сек",600,270,WHITE,M,True)
        draw_text(f"Монеты за заезд: {self.run_coins}   Убийств: {self.kills}",600,330,CYAN,F,True)
        draw_text("ENTER — снова   G — гараж   ESC — меню",600,455,WHITE,F,True)
    def draw(self):
        if self.state=="menu": self.menu()
        elif self.state=="run": self.draw_run()
        elif self.state=="garage": self.garage()
        elif self.state=="shop": self.shop()
        elif self.state=="maps": self.map_screen()
        elif self.state=="stats": self.stats()
        elif self.state=="result": self.result()
        elif self.state=="pause":
            self.draw_run(); panel((350,260,500,180),(15,22,38),(100,140,180))
            draw_text("ПАУЗА",600,305,GOLD,L,True)
            draw_text("ESC — продолжить   M — меню",600,385,WHITE,F,True)
    def handle(self,e):
        if e.type==pygame.QUIT: save(); pygame.quit(); sys.exit()
        if e.type!=pygame.KEYDOWN:return
        k=e.key
        if self.state=="menu":
            if k==pygame.K_RETURN: self.reset_run(); self.state="run"
            elif k==pygame.K_g:self.state="garage"
            elif k==pygame.K_b:self.bike_idx=0; self.state="shop"
            elif k==pygame.K_m:self.map_idx=list(MAPS).index(data["map"]); self.state="maps"
            elif k==pygame.K_t:self.state="stats"
            elif k==pygame.K_ESCAPE:save(); pygame.quit(); sys.exit()
        elif self.state=="run":
            if k==pygame.K_ESCAPE:self.state="pause"
            elif k in (pygame.K_LEFT,pygame.K_a):self.lane=max(0,self.lane-1)
            elif k in (pygame.K_RIGHT,pygame.K_d):self.lane=min(2,self.lane+1)
            elif k==pygame.K_SPACE and self.grounded:
                self.jump_v=-620-data["parts"]["jump"]*8; self.grounded=False
            elif k==pygame.K_j:self.fire()
            elif k==pygame.K_g:self.throw_grenade()
        elif self.state=="pause":
            if k==pygame.K_ESCAPE:self.state="run"
            elif k==pygame.K_m:self.state="menu"
        elif self.state=="garage":
            if k==pygame.K_ESCAPE:self.state="menu"
            elif pygame.K_1<=k<=pygame.K_7:
                n=list(PARTS)[k-pygame.K_1]; key=PART_KEYS[n]; lvl=data["parts"][key]
                cost=100+lvl*75
                if lvl<PARTS[n] and data["coins"]>=cost:
                    data["coins"]-=cost;data["parts"][key]+=1;save()
        elif self.state=="shop":
            names=list(BIKES)
            if k==pygame.K_ESCAPE:self.state="menu"
            elif k in (pygame.K_LEFT,pygame.K_a):self.bike_idx=(self.bike_idx-1)%len(names)
            elif k in (pygame.K_RIGHT,pygame.K_d):self.bike_idx=(self.bike_idx+1)%len(names)
            elif k==pygame.K_RETURN:
                n=names[self.bike_idx]; price=BIKES[n][1]
                if n in data["owned"]:data["bike"]=n
                elif data["coins"]>=price:
                    data["coins"]-=price;data["owned"].append(n);data["bike"]=n
                save()
        elif self.state=="maps":
            names=list(MAPS)
            if k==pygame.K_ESCAPE:self.state="menu"
            elif k in (pygame.K_LEFT,pygame.K_a):self.map_idx=(self.map_idx-1)%len(names)
            elif k in (pygame.K_RIGHT,pygame.K_d):self.map_idx=(self.map_idx+1)%len(names)
            elif k==pygame.K_RETURN:data["map"]=names[self.map_idx];save();self.state="menu"
        elif self.state=="stats" and k==pygame.K_ESCAPE:self.state="menu"
        elif self.state=="result":
            if k==pygame.K_RETURN:self.reset_run();self.state="run"
            elif k==pygame.K_g:self.state="garage"
            elif k==pygame.K_ESCAPE:self.state="menu"

def main():
    g=Game()
    while True:
        dt=min(clock.tick(60)/1000,.04)
        for e in pygame.event.get():g.handle(e)
        if g.state=="run":g.update(dt)
        else:g.t+=dt*60
        g.draw()
        pygame.display.flip()

if __name__=="__main__":main()
