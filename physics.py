import pymunk, pygame, random
import pymunk.pygame_util
from sys import exit

pymunk.pygame_util.positive_y_is_up = False

pygame.init()
screen = pygame.display.set_mode((800,800))
clock = pygame.time.Clock()
fps = 50

space = pymunk.Space()  

class Ball():
	def __init__(self, x, y, collision_type):
		self.radius = 20
		self.body = pymunk.Body()
		self.body.velocity = (random.uniform(-400, 400), random.uniform(-400, 400))
		self.body.position = (x,y)
		self.shape = pymunk.Circle(self.body, self.radius)
		self.shape.elasticity = 0.8
		self.shape.density = 1
		self.shape.collision_type = collision_type

		space.add(self.body, self.shape)

	def draw(self):
		x, y = self.body.position
		pygame.draw.circle(screen, ('white'), (x, y), self.radius)

def collision_detect():
	try:
		collision = ball.shape.shapes_collide(ball2.shape)
		if collision.points:
			print("Collision!")
	except AssertionError:
			pass

ball = Ball(400, 200, 1)
ball2 = Ball(400,300, 2)


while True:
	for event in pygame.event.get():
		if event.type == pygame.QUIT:
			pygame.quit()
			exit()

	collision_detect()

	screen.fill('grey25')
	ball.draw()
	ball2.draw()

	pygame.display.update()
	clock.tick(fps)
	space.step(1/fps)