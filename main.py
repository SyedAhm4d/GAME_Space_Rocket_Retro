from turtle import Turtle, Screen
import time,random,pygame,threading
pygame.mixer.init()

def play_sound(filename):
    def _play():
        sound = pygame.mixer.Sound(filename)
        sound.play()
    threading.Thread(target=_play, daemon=True).start()

SHIELDS=[]

def smooth_ramp(n, N=30, a=0.5, b=1.5, power=2):
    return a + (b - a) * (n / N) ** power

def create_brick(x, y, stretch_len=1, stretch_wid=0.1, color="blue"):
    t = Turtle()
    t.penup()
    t.shape("square")
    t.color(color)
    t.shapesize(stretch_len, stretch_wid)
    t.goto(x, y)
    SHIELDS.append(t)
    return t

def draw_shield_arrow(center_x=0, center_y=0, layers=15, spacing_x=1, spacing_y=14, color="blue"):
    turtles = []

    for i in range(layers):
        # Left slant arm
        x1 = center_x - i * spacing_x
        y1 = center_y - i * smooth_ramp(i)
        turtles.append(create_brick(x1, y1, stretch_len=1, color=color))

        # Right slant arm
        x2 = center_x + i * spacing_x
        y2 = center_y - i * smooth_ramp(i)
        turtles.append(create_brick(x2, y2, stretch_len=1, color=color))

    return turtles

HEIGHT = 700
WIDTH = 600

STEP = 5
SHOOTER_COLOR='green'
GOLI_COLOR='orange'
GOLI_STEP=7


ALIEN_STEP = [1.5,1.5,1.5,1.5]
# ALIEN_STEP = [3,3,3,3]
ALIEN_COLOR='purple'
ALIEN_DOWN_STEP=5
ALIEN_GOLI_STEP=3
ALIEN_GOLI_COLOR='silver'

class SpaceShooter:

    def __init__(self):
        self.goli_hit=False
        self.alien_goli_hit=True
        self.hearts=[None,None,None,None]

        self.setup_screen()

        self.setup_shooter()
        self.shoot()
        self.setup_aliens()
        self.alien_shoot()
        self.setup_heart()

        self.setup_shield(-WIDTH/3,-HEIGHT/4)
        self.setup_shield(0,-HEIGHT/4)
        self.setup_shield(WIDTH/3,-HEIGHT/4)

        while True:
            self.screen.update()
            self.goli_move()
            self.alien_move()
            self.alien_goli_move()
            self.detect_collision()
            self.collision_goli()

        self.screen.mainloop()

    def setup_shield(self,x,y):
        draw_shield_arrow(center_x=x, center_y=y, layers=30, spacing_x=3, spacing_y=5, color="blue")
        draw_shield_arrow(center_x=x, center_y=y+20, layers=30, spacing_x=3, spacing_y=5, color='yellow')

    def setup_screen(self):
        self.screen = Screen()
        self.screen.bgcolor('black')
        self.screen.listen()
        self.screen.setup(height=HEIGHT, width=WIDTH+100)
        self.screen.tracer(0)
        self.screen.onkey(self.goli_back,'space')

    def setup_shooter(self):
        self.paddle = Turtle(shape='square')
        self.paddle.penup()
        self.paddle.color(SHOOTER_COLOR)
        self.paddle.shapesize(0.5, 2)
        self.paddle.goto(0, -HEIGHT / 2 + 30)

        self.gun = Turtle(shape='triangle')
        self.gun.left(90)
        self.gun.color(SHOOTER_COLOR)
        self.gun.shapesize(0.4, 0.4)
        self.gun.penup()
        self.gun.goto(self.paddle.xcor(), self.paddle.ycor() + 8)
        self.screen.onkeypress(self.move_left, 'Left')
        self.screen.onkeypress(self.move_right, 'Right')

    def setup_aliens(self):
        self.aliens=[]
        self.row1, self.row2, self.row3, self.row4 = [], [], [], []
        self.rows = [self.row1, self.row2, self.row3, self.row4]
        for items in range(4):
            for item in range(10):
                turtle = Turtle(shape='turtle')
                turtle.setheading(270)
                turtle.color(ALIEN_COLOR)
                turtle.penup()
                self.rows[items].append(turtle)
                self.aliens.append(turtle)
        print(len(self.row1))
        for I, row in enumerate(self.rows):
            for i, alien in enumerate(row):
                alien.goto(row[i - 1].xcor() + 40, row[i - 1].ycor()) if i != 0 else alien.goto(
                    -WIDTH / 2 + (I + 1) * 50, HEIGHT / 2 - (I + 1) * 50)
                print(i, alien.pos())

    def setup_heart(self):
        for i,item in enumerate(self.hearts):
            t=Turtle(shape='square')
            t.shapesize(0.5,2)
            t.color('red')
            t.penup()
            self.hearts[i]=t
            if i==0:
                t.goto(-WIDTH/2,HEIGHT/2-20)
            else:
                t.goto(self.hearts[i-1].xcor()+50,self.hearts[i-1].ycor())

    def shoot(self):
        self.goli = Turtle(shape='square')
        self.goli.penup()
        self.goli.color(GOLI_COLOR)
        self.goli.goto(self.gun.xcor(), self.gun.ycor())
        self.goli.shapesize(0.5, 0.1)

    def alien_shoot(self):
        self.alien_goli=[]
        for item in range(5):
            goli = Turtle(shape='square')
            goli.penup()
            goli.color(ALIEN_GOLI_COLOR)
            index=random.randint(0,len(self.aliens)-1)
            goli.goto(self.aliens[index].xcor(), self.aliens[index].ycor())
            goli.shapesize(0.5, 0.1)
            self.alien_goli.append(goli)

    def goli_back(self):
        self.goli.goto(self.gun.xcor(), self.gun.ycor())

    def goli_move(self):
        if self.goli.ycor() > HEIGHT / 2 or self.goli_hit:
            self.goli.goto(self.gun.xcor(), self.gun.ycor())
            self.goli_hit=False
        self.goli.goto(self.goli.xcor(), self.goli.ycor() + GOLI_STEP)

    def alien_goli_move(self):
        for goli in self.alien_goli:
            if goli.ycor() < -HEIGHT / 2 or self.collision(goli) or self.collision_shield(goli):
                index = random.randint(0,len(self.aliens)-1)
                goli.goto(self.aliens[index].xcor(), self.aliens[index].ycor())
            goli.goto(goli.xcor(), goli.ycor() - ALIEN_GOLI_STEP)
        time.sleep(0.000001)

    def alien_move(self):
        for row_num, row in enumerate(self.rows):
            for alien_num, alien in enumerate(row):
                if ALIEN_STEP[row_num]>0:  #moving toward the right side of the screen than if exceeding boundary the turtle should move ahead and then reveres direction
                    if alien.xcor() + ALIEN_STEP[row_num] < WIDTH / 2:
                        alien.goto(alien.xcor() + ALIEN_STEP[row_num], alien.ycor())
                    else:
                        alien.goto(alien.xcor() + ALIEN_STEP[row_num], alien.ycor())
                        ALIEN_STEP[row_num]*=-1
                        for item in row:
                            item.goto(item.xcor(),item.ycor()-ALIEN_DOWN_STEP)
                else:                      #moving toward the left side of the screen than if exceeding boundary the turtle should revere the direction and then move
                    if alien.xcor() + ALIEN_STEP[row_num] > -WIDTH / 2:
                        alien.goto(alien.xcor() + ALIEN_STEP[row_num], alien.ycor())
                    else:
                        ALIEN_STEP[row_num]*=-1
                        alien.goto(alien.xcor() + ALIEN_STEP[row_num], alien.ycor())
                        for item in row:
                            item.goto(item.xcor(),item.ycor()-ALIEN_DOWN_STEP)

    def move_left(self):
        if -WIDTH / 2 < self.paddle.xcor() - STEP:
            self.paddle.goto(self.paddle.xcor() - STEP, self.paddle.ycor())
            self.rearrange_shooter()

    def move_right(self):
        if self.paddle.xcor() + STEP < WIDTH / 2:
            self.paddle.goto(self.paddle.xcor() + STEP, self.paddle.ycor())
            self.rearrange_shooter()

    def rearrange_shooter(self):
        self.gun.goto(self.paddle.xcor(), self.paddle.ycor() + 8)

    def detect_collision(self):
        for alien in self.aliens:
            if alien.distance(self.goli.pos())<12:
                alien.hideturtle()
                self.aliens.remove(alien)
                self.goli_hit=True
                self.goli_move()

        for brick in SHIELDS:
            if abs(brick.xcor()-self.goli.xcor())<=2 and brick.ycor()-self.goli.ycor()<20:
                brick.hideturtle()
                SHIELDS.remove(brick)
                self.goli_hit = True
                self.goli_move()

    def collision(self,goli):
        if self.paddle.distance(goli.pos())<20:
            self.paddle.goto(-WIDTH/2+30,-HEIGHT/2+30)
            self.rearrange_shooter()
            if len(self.hearts)>0:
                self.hearts[-1].hideturtle()
                del self.hearts[-1]
            else:
                self.print_gameover()
            return True

    def collision_shield(self,goli):
        for brick in SHIELDS:
            if abs(brick.xcor()-goli.xcor())<3 and abs(brick.ycor() - goli.ycor()) < 20:
                self.screen.update()
                brick.hideturtle()
                SHIELDS.remove(brick)
                self.screen.update()
                return True

    def collision_goli(self):
        for item in self.alien_goli:
            if abs(item.xcor()-self.goli.xcor())<=3 and abs(item.ycor()-self.goli.ycor())<20:
                self.goli_hit = True
                self.goli_move()
                index = random.randint(0,len(self.aliens)-1)
                item.goto(self.aliens[index].xcor(), self.aliens[index].ycor())
                break

    def print_gameover(self):
        writer=Turtle()
        writer.color('white')
        writer.penup()
        font=16
        play_sound('end.mp3')
        while font<50:
            writer.clear()
            writer.write("Game Over!", align="center", font=('Arcade Normal', font, "bold"))
            font+=4
            time.sleep(0.03)
        time.sleep(2)
        exit()

SpaceShooter()
