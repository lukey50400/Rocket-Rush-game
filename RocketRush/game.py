import pygame, random 

pygame.init()

pygame.display.set_caption("Rocket Rush")
pygame.display.set_icon(pygame.image.load("images/rocket.png"))

# SCREEN variables
SCREEN_WIDTH = 450
SCREEN_HEIGHT = 780
BG = pygame.image.load("images/backround1.png")
FONT = pygame.font.SysFont("Russo One", 35)
SCREEN = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
clock = pygame.time.Clock()
camera_offset_y = 0
win_sound = pygame.mixer.Sound("sound/win_sound.wav")
milestone_triggered = False


#music
pygame.mixer.music.load("sound/bg_music.mp3")
pygame.mixer.music.set_volume(0.1)
pygame.mixer.music.play()

#starting platform
starting_platform = pygame.Rect(0, 450, 450,10 )
starting_platform_look = pygame.image.load("images/startingplatform.png")
has_lifted_off = False


# player variables
PLAYER_WIDTH =65
PLAYER_HEIGHT = 120
player = pygame.transform.scale(pygame.image.load("images/rocket.png"), (PLAYER_WIDTH, PLAYER_HEIGHT))
PLAYER1 = pygame.Rect(
    SCREEN_WIDTH / 2 - PLAYER_WIDTH / 2,
    starting_platform.y - PLAYER_HEIGHT,
    PLAYER_WIDTH,
    PLAYER_HEIGHT
)

player_vel = 1
player_side_speed = 10
rocket_crash = pygame.mixer.Sound("sound/Rocket_crash.wav")


#measurement variables

max_altitude = 0
speed = 0
altitude = 0
max_speed = 20
gravity = 0.1
max_gravity = 100
scroll = speed
#collistion variable
hit = False

#fuel variables
fuel_image = pygame.transform.scale(pygame.image.load("images/fuel.png"), (25, 25))
fuel = 100
max_fuel = 100
fuel_pickups = []
last_fuel_spawn_alt = 0
fuel_collect = pygame.mixer.Sound("sound/fuel_collect.wav")


def draw(BG, player, starting_platform_look, altitude, fuel):
    rel_y = (scroll - camera_offset_y) % SCREEN_HEIGHT
    if altitude >= 100000:
        BG = pygame.image.load("images/backround2.png")
    elif altitude < 99999:
        BG = pygame.image.load("images/backround1.png")

    SCREEN.blit(BG, (0, rel_y - SCREEN_HEIGHT))
    SCREEN.blit(BG, (0, rel_y))
    SCREEN.blit(FONT.render(f"{int(player_vel)} M/s", 1, "purple"), (8, 750))
    SCREEN.blit(FONT.render(f"{int(altitude)}M Alt", 1, "purple"), (SCREEN_WIDTH / 2.5, 750))    
    SCREEN.blit(FONT.render(f" {int(fuel)}% fuel", 1, "purple"), (327, 750))
    SCREEN.blit(player, (PLAYER1.x, PLAYER1.y - camera_offset_y))
    SCREEN.blit(starting_platform_look, (0, starting_platform.y - camera_offset_y))
    for pickup in fuel_pickups:
        SCREEN.blit(fuel_image, (pickup.x, pickup.y - camera_offset_y))

def draw_game_over(max_altitude):
    lost_text = FONT.render(f"You Lost! {round(max_altitude)}M.", 1, "black")
    SCREEN.blit(lost_text, (SCREEN_WIDTH/2 - lost_text.get_width()/2, SCREEN_HEIGHT/2 - lost_text.get_height()/2))


# checks location for speed variable
prev_y = PLAYER1.y

#keeps tab open
run = True

#loop for game
while run:
    clock.tick(30)
    keys = pygame.key.get_pressed()

    if not has_lifted_off and PLAYER1.y < 450 - PLAYER_HEIGHT:
        has_lifted_off = True

    if has_lifted_off:
        if (keys[pygame.K_UP] or keys[pygame.K_w]) and fuel > 0:
            scroll += player_vel
        else:
            scroll -= gravity
    else:
        scroll = 0

    if PLAYER1.colliderect(starting_platform):
        PLAYER1.y = starting_platform.y - PLAYER_HEIGHT


    
    #keybinds

    if (keys[pygame.K_LEFT] or keys[pygame.K_a]) and PLAYER1.x - player_side_speed >= 0:
        PLAYER1.x -= player_side_speed
    if (keys[pygame.K_RIGHT] or keys[pygame.K_d]) and PLAYER1.x + player_side_speed + PLAYER_WIDTH <= SCREEN_WIDTH:
        PLAYER1.x += player_side_speed
    # Only allow upward movement if there is fuel
    if (keys[pygame.K_UP] or keys[pygame.K_w]) and fuel > 0:
        fuel = max(0, fuel - 0.1) # Consume fuel
    
    #does spedometer
    speed = prev_y - PLAYER1.y
    prev_y = PLAYER1.y
    speed = abs(int(speed * 2))
    
    #does altitude
    altitude = int(scroll) // 1 
    altitude = altitude / 95
    if altitude > max_altitude:
        max_altitude = altitude
    
    #gravity
    if (keys[pygame.K_UP] or keys[pygame.K_w]) and fuel > 0:
        gravity = 0.1
        PLAYER1.y -= player_vel # Apply thrust
    else:
        gravity += 0.08
    PLAYER1.y += gravity # Apply gravity
    gravity = min(gravity, max_gravity)
    
    #acckeration for rocket/player
    if (keys[pygame.K_w] or keys[pygame.K_UP]) and fuel > 0:
        player_vel += 0.1  # Accelerate upward gradually
       
    else:
        player_vel = 1 
    
    player_vel = min(player_vel, max_speed)

    # Fuel pickup generation
    if altitude > last_fuel_spawn_alt + 30: 
        last_fuel_spawn_alt = altitude
        # Spawn fuel can above the screen
        fuel_x = random.randint(20, SCREEN_WIDTH - 60)
        fuel_y = PLAYER1.y - SCREEN_HEIGHT 
        fuel_pickups.append(pygame.Rect(fuel_x, fuel_y, 25, 25))

    # Fuel pickup collision
    for pickup in fuel_pickups[:]:
        if PLAYER1.colliderect(pickup):
            fuel_collect.play() 
            fuel_pickups.remove(pickup)
            fuel = min(max_fuel, fuel + 30)

    if altitude >= 100000 and not milestone_triggered:
        win_sound.play()
        milestone_triggered = True
    
    camera_offset_y = PLAYER1.y - SCREEN_HEIGHT // 2 + PLAYER_HEIGHT // 2

    #collision
    if PLAYER1.colliderect(starting_platform) and speed >= 1:
        hit = True


    if PLAYER1.y + PLAYER_HEIGHT > SCREEN_HEIGHT:
        PLAYER1.y = SCREEN_HEIGHT - PLAYER_HEIGHT



    #event loop
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False

    #collision
    if hit:
        rocket_crash.play()
        draw_game_over(max_altitude)
        pygame.display.update()
        pygame.time.delay(5000) 
        run = False
    else:
        draw(BG, player, starting_platform_look, altitude, fuel)
        pygame.display.update()
    
pygame.quit()