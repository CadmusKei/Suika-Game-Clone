import pygame, pymunk, math, random, pymunk.pygame_util
from sys import exit 
from debug import debug
pymunk.pygame_util.positive_y_is_up = False

win_width, win_height = 700, 800

#Pygame
pygame.init()
screen = pygame.display.set_mode((win_width, win_height))
pygame.display.set_caption('Suika')
clock = pygame.time.Clock()
fps = 60
pixel_font_title = pygame.font.Font('Font/Pixeltype.ttf', 150)
pixel_font = pygame.font.Font('Font/Pixeltype.ttf', 90)
game_active = False
menu_active = True
pygame.mouse.set_visible(False)

#Pymunk
space = pymunk.Space()
grav_x = 0
grav_y = 500
space.gravity = (grav_x, grav_y)

static_lines = [
	pymunk.Segment(space.static_body, (0, win_height-50), (win_width, win_height-50), 1),
	pymunk.Segment(space.static_body, (0,  win_height-50), (0, win_height-500), 50),  
	pymunk.Segment(space.static_body, (win_width, win_height-50), (win_width, win_height-500), 52) 
]
for line in static_lines:
	line.elasticity = 0.5
	line.friction = 1
	space.add(line)

class Game_Handler():
	def __init__(self):
		self.fruit_types = ['WildBerry', 'BlueBerry', 'Cherry', 'Jackfruit', 'ElderBerry']
		self.index = 0
		self.fruit = self.fruit_types[self.index]
		self.new_fruit = [random.randint(0, 3) for _ in range(4)]
		self.image = pygame.image.load(f'Graphics/Fruits/{self.fruit}.png')
		mouse = pygame.mouse.get_pos()
		self.rect = self.image.get_rect(center = ((mouse[0]) , 200))

		self.fruit_images = {}

		for fruit in self.fruit_types:
			original = pygame.image.load(f'Graphics/Fruits/{fruit}.png').convert_alpha()
			scaled = pygame.transform.rotozoom(original, 0, 0.75)
			self.fruit_images[fruit] = scaled

	def choose_pos(self):
		self.fruit = self.fruit_types[self.index]
		self.image = pygame.image.load(f'Graphics/Fruits/{self.fruit}.png')
		mouse = pygame.mouse.get_pos()

		if mouse[0] < 650 and mouse[0] > 50: 
			self.rect = self.image.get_rect(center = ((mouse[0]) , 200))

	def generate_new_fruit(self):
		self.index = self.new_fruit[0]
		self.new_fruit.pop(0)
		self.new_fruit.append(random.randint(0,3))
		self.fruit = self.fruit_types[self.index]
		self.image = pygame.image.load(f'Graphics/Fruits/{self.fruit}.png')

	def drop_fruit(self):
		mouse = pygame.mouse.get_just_pressed()
		if mouse[0]:
			fruit_group.add(Fruit(self.index, self.rect.center))
			self.generate_new_fruit()   

	def illustrate_next_fruit(self):
		x = 420
		y = 110
		rounded_rect_surf = pygame.Surface((320, 120), pygame.SRCALPHA)
		rounded_rect_color = (187, 255, 253, 50) 
		pygame.draw.rect(rounded_rect_surf, rounded_rect_color, (0, 0, 320, 120), border_radius=60)
		next_1 = pygame.image.load(f'Graphics/Fruits/{self.fruit_types[self.new_fruit[0]]}.png')
		next_1 = pygame.transform.rotozoom(next_1, 0, 0.75)
		next_1_rect = next_1.get_rect(bottomright=(x, y))
		next_2 = pygame.image.load(f'Graphics/Fruits/{self.fruit_types[self.new_fruit[1]]}.png')
		next_2 = pygame.transform.rotozoom(next_2, 0, 0.75)
		next_2_rect = next_2.get_rect(bottomright=(x+100, y))
		next_3 = pygame.image.load(f'Graphics/Fruits/{self.fruit_types[self.new_fruit[2]]}.png')
		next_3 = pygame.transform.rotozoom(next_3, 0, 0.75)
		next_3_rect = next_3.get_rect(bottomright=(x+200, y))
		screen.blit(rounded_rect_surf, (x - 60, y - 60))
		screen.blit(next_1, next_1_rect.center)
		screen.blit(next_2, next_2_rect.center)
		screen.blit(next_3, next_3_rect.center)

	def update(self):
		self.choose_pos()
		self.drop_fruit()
		self.illustrate_next_fruit()
		screen.blit(self.image, self.rect)
		
class Fruit(pygame.sprite.Sprite):
	def __init__(self, index, pos):
		super().__init__()

		self.index = index
		self.fruit_radius = [14, 23, 37, 56, 73]
		self.radius = self.fruit_radius[index]
		self.mass = self.radius*10000
		self.moment = pymunk.moment_for_circle(self.mass, 0, self.radius)

		self.body = pymunk.Body(self.mass, self.moment)
		self.body.position = pos
		self.shape = pymunk.Circle(self.body, self.radius)
		self.shape.elasticity = 0.4
		self.shape.friction = 0.8
		space.add(self.body, self.shape)

		self.fruit_types = ['WildBerry', 'BlueBerry', 'Cherry', 'Jackfruit', 'ElderBerry']
		self.fruit = self.fruit_types[index]
		self.image = pygame.image.load(f'Graphics/Fruits/{self.fruit}.png')
		self.og_image = pygame.image.load(f'Graphics/Fruits/{self.fruit}.png')
		self.rect = self.image.get_rect(center=self.body.position)
		self.mask = pygame.mask.from_surface(self.og_image)

		self.can_merge = True
		self.merge_cooldown = 20
		self.last_merge_time = 0

		self.timer_started = False
		self.timer_start_time = 0

	def update_physics_info(self):
		pos = self.body.position
		angle = self.body.angle
		space.remove(self.body, self.shape)

		self.radius = self.fruit_radius[self.index]
		self.mass = self.radius * 10000
		self.moment = pymunk.moment_for_circle(self.mass, 0, self.radius)

		self.body = pymunk.Body(self.mass, self.moment)
		self.body.position = pos
		self.body.angle = angle
		self.shape = pymunk.Circle(self.body, self.radius)
		self.shape.elasticity = 0.4
		self.shape.friction = 0.8
		space.add(self.body, self.shape)

	def collision_detect(self, fruits, fruits_to_remove):

		for fruit in fruits:
			if fruit is self: continue
			if not self.can_merge or not fruit.can_merge: continue
			if self.fruit != fruit.fruit: continue
			if fruit in fruits_to_remove or self in fruits_to_remove: continue

			offset = (int(fruit.rect.left - self.rect.left), int(fruit.rect.top - self.rect.top))
			if self.mask.overlap(fruit.mask, offset):
				self.merge(fruit, fruits_to_remove)
		
	def merge(self, fruit, fruits_to_remove):
		if id(self) > id(fruit): return

		self.index += 1
		if self.index >= len(self.fruit_radius):
			fruits_to_remove.append(self)
			fruits_to_remove.append(fruit)
		else:
			self.fruit = self.fruit_types[self.index]
			self.og_image = pygame.image.load(f'Graphics/Fruits/{self.fruit}.png')
			self.image = self.og_image
			self.mask = pygame.mask.from_surface(self.og_image)
			self.update_physics_info()
			fruits_to_remove.append(fruit)

		self.can_merge = False
		fruit.can_merge = False
		self.last_merge_time = self.current_time
		fruit.last_merge_time = self.current_time

	def game_over(self, game_active, menu_active):
		# if self.rect.y <= 320:
		# 	debug('Oh NO!', 100, 100)
		# 	if not self.timer_started:
		# 		self.timer_started = True
		# 		self.timer_start_time = pygame.time.get_ticks()
		# if self.timer_started:
		# 	if pygame.time.get_ticks() - self.timer_start_time >= 4000:
		# 		game_active = False
		# 		menu_active = True
		pass


	def update(self, fruits, fruits_to_remove, game_active, menu_active):

		angle = math.degrees(self.body.angle)  
		self.image = pygame.transform.rotate(self.og_image, angle)
		self.rect = self.image.get_rect(center=(self.body.position))
		self.mask = pygame.mask.from_surface(self.image)

		self.current_time = pygame.time.get_ticks()
		if not self.can_merge and self.current_time - self.last_merge_time >= self.merge_cooldown:
			self.can_merge = True

		self.collision_detect(fruits, fruits_to_remove)

		self.game_over(game_active, menu_active)
		

fruit_group = pygame.sprite.Group()

left_wall_surf = pygame.image.load('Graphics/Map/Container/WallLeft.png')
left_wall_rect = left_wall_surf.get_rect(bottomleft = (0, (win_height)))

right_wall_surf = pygame.image.load('Graphics/Map/Container/WallRight.png')
right_wall_rect = right_wall_surf.get_rect(bottomright = (win_width, (win_height)))

floor_surf = pygame.image.load('Graphics/Map/Container/Floor.png')
floor_rect = floor_surf.get_rect(center =(350, (win_height-25)))

backend_surf = pygame.image.load('Graphics/Map/Container/Backend.png')
backend_rect = backend_surf.get_rect(bottomleft =(50, (win_height-50)))
background_surf = pygame.image.load('Graphics/Map/Background/Background.png')
background_x = 0
background_rect = background_surf.get_rect(bottomleft =(background_x, (win_height)))

lefttop_surf = pygame.image.load('Graphics/Map/Container/LeftTop.png')
lefttop_rect = lefttop_surf.get_rect(bottomleft =(0, (win_height-550)))

righttop_surf = pygame.image.load('Graphics/Map/Container/RightTop.png')
righttop_rect = righttop_surf.get_rect(bottomright =(win_width, (win_height-550)))

leafdeco_surf = pygame.image.load('Graphics/Map/Container/Leaves Deco.png')
leafdeco_rect = righttop_surf.get_rect(bottomleft =(0, (230)))

cross = pygame.image.load('Graphics/Menu/Exit 1.png')
cross_rect = cross.get_rect(center = (50,50))

# Menu
mouse_surf = pygame.image.load('Graphics/Menu/Mouse.png')
mouse_rect = mouse_surf.get_rect(center = (win_width, win_height))

menu_background_surf = pygame.image.load('Graphics/Menu/Sky.png')
menu_background_x = 0
menu_background_rect = menu_background_surf.get_rect(bottomleft =(menu_background_x, (win_height)))

button1_surf = pygame.image.load('Graphics/Menu/Button 1.png')
button1_rect = button1_surf.get_rect(center =(win_width/2, (win_height/2)))

button2_surf = pygame.image.load('Graphics/Menu/Button 1.png')
button2_rect = button2_surf.get_rect(center =(win_width/2, (win_height/2+170)))

title = pixel_font_title.render('Kei\'s Suika', False, 'White')
title_rect = title.get_rect(center = (win_width/2, 230))

start = pixel_font.render('Start', False, (190, 135, 92))
start_rect = start.get_rect(center = (button1_rect.center))
start_rect.y += 6

exit_surf = pixel_font.render('Exit', False, (190, 135, 92))
exit_rect = exit_surf.get_rect(center = (button2_rect.center))
exit_rect.y += 6

game_handler = Game_Handler()

while True:
	for event in pygame.event.get():
		if event.type == pygame.QUIT:
			pygame.quit()
			exit()
	if game_active: 

		background_x-=0.5
		background_rect.x= int(background_x)
		if background_x <= -2800:
			background_x = 0
	
		screen.blit(background_surf, background_rect)
		screen.blit(backend_surf, backend_rect)
		screen.blit(left_wall_surf, left_wall_rect)
		screen.blit(right_wall_surf, right_wall_rect)
		screen.blit(floor_surf, floor_rect)
		screen.blit(lefttop_surf, lefttop_rect)
		screen.blit(righttop_surf, righttop_rect)

		fruits_to_remove = []
		fruit_group.update(fruit_group.sprites(), fruits_to_remove, game_active, menu_active)
		for fruit in fruits_to_remove:
			space.remove(fruit.body, fruit.shape)
			fruit.kill()

		fruit_group.draw(screen) 
		game_handler.update()

		screen.blit(leafdeco_surf, leafdeco_rect)

		mouse = pygame.mouse.get_pos()
		mouse_rect.center = mouse

		if cross_rect.collidepoint(mouse):
			cross = pygame.image.load('Graphics/Menu/Exit 2.png')
			pressed = pygame.mouse.get_just_pressed()
			if pressed[0]:
				game_active = False
				menu_active = True
		else: cross = pygame.image.load('Graphics/Menu/Exit 1.png')
		
		screen.blit(cross, cross_rect)
		screen.blit(mouse_surf, mouse_rect)

	# Menu
	elif menu_active and not game_active:
		mouse = pygame.mouse.get_pos()
		mouse_rect.center= mouse

		menu_background_x-=0.6
		menu_background_rect.x= int(menu_background_x)
		if menu_background_x <= -2800:
			menu_background_x = 0
		screen.blit(menu_background_surf, menu_background_rect)
		
		if button1_rect.collidepoint(mouse):
			button1_surf = pygame.image.load('Graphics/Menu/Button 2.png')
			pressed = pygame.mouse.get_just_pressed()
			if pressed[0]:
				game_active = True
				menu_active = False
		else:
			button1_surf = pygame.image.load('Graphics/Menu/Button 1.png')
		if button2_rect.collidepoint(mouse):
			button2_surf = pygame.image.load('Graphics/Menu/Button 2.png')
			pressed = pygame.mouse.get_just_pressed()
			if pressed[0]:
				pygame.quit()
				quit()
		else:
			button2_surf = pygame.image.load('Graphics/Menu/Button 1.png')

		screen.blit(button1_surf, button1_rect)
		screen.blit(button2_surf, button2_rect)
		screen.blit(start, start_rect)
		screen.blit(exit_surf, exit_rect)
		screen.blit(title, title_rect)
		screen.blit(mouse_surf, mouse_rect)
		
	space.step(1/fps)
	pygame.display.update()
	clock.tick(fps)