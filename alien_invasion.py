import sys 

import pygame

from settings import Settings

from ship import Ship

from bullet import Bullet

from alien import Alien

from time import sleep

from game_stats import GameStats


class AlienInvasion:
    """Overall class to manage game assets and behavior."""

    def __init__(self):
        """Initialize the game, and create game resources."""
        pygame.init() 
        self.settings = Settings() #an object grom class settings
        self.screen =pygame.display.set_mode((0, 0), pygame.FULLSCREEN) #showing the game width and heghit in full size
        self.settings.screen_width = self.screen.get_rect().width #giving a width to the screeen 
        self.settings.screen_height = self.screen.get_rect().height #giving a height to the screeen 
        pygame.display.set_caption("Alien Invasion") # title name
        # Create an instance to store game statistics.
        self.stats = GameStats(self)
  
        self.ship = Ship(self)
        self.bullets = pygame.sprite.Group()
        self.aliens = pygame.sprite.Group()

        self._create_fleet()


    def run_game(self):
        '''start the main loop for the game.'''

        while True:  #setting a while for keep showing 
            self._check_events() #it will go to method and see what am going to type
            if self.stats.game_active:
                self.ship.update() #to opdate the ship every time event happend
                self._update_bullets() #mshan a3ml update ll bullets
                self._update_aliens()
            self._update_screen() #kol mara ben3ad el loop b3`er el screen lshe gded

    def _check_events(self):
            #Watch for mouse key board events
            for event in pygame.event.get():# event == elkabseh mn el keyboard kol marah bkbs kbseh b7tha bl event w bsaal 
                if event.type == pygame.QUIT:
                    sys.exit()  #eza kant quit etla3 braa
                elif event.type == pygame.KEYDOWN:#when i press the button
                      self._check_keydown_events(event)                    
                elif event.type == pygame.KEYUP: # lma bshel ede 3n el button
                      self._check_keyup_events(event)                    
    
    def _check_keydown_events(self ,event):
            """Respond to keypresses."""
            if event.key == pygame.K_RIGHT:
                self.ship.moving_right = True
            elif event.key == pygame.K_LEFT:
                self.ship.moving_left = True
            elif event.key == pygame.K_q:
                 sys.exit()
            elif event.key == pygame.K_SPACE:
                 self._fire_bullet()
   
    def _check_keyup_events(self ,event):
            if event.key == pygame.K_RIGHT:
                self.ship.moving_right = False
            elif event.key == pygame.K_LEFT:
                self.ship.moving_left = False    

    def _update_bullets(self):
             # Update bullet positions.
            self.bullets.update() 
            # Get rid of bullets that have disappeared.
            for bullet in self.bullets.copy():
                    if bullet.rect.bottom <= 0:#removing the shoted bullets
                        self.bullets.remove(bullet)

            self._check_bullet_alien_collisions()


    def _ship_hit(self):
        """Respond to the ship being hit by an alien."""
        
        if self.stats.ships_left > 0:
            # Decrement ships_left.
            self.stats.ships_left -= 1
            # Get rid of any remaining aliens and bullets.
            self.aliens.empty()
            self.bullets.empty()
            # Create a new fleet and center the ship.
            self._create_fleet()
            self.ship.center_ship()
            # Pause.
            sleep(0.5)
        else:
            self.stats.game_active = False

        
    def _check_bullet_alien_collisions(self):
        """Respond to bullet-alien collisions."""
        # Remove any bullets and aliens that have collided.
        #    get rid of the bullet and the alien.        
        collisions = pygame.sprite.groupcollide(
                self.bullets, self.aliens, False, True)
        if not self.aliens:
                # Destroy existing bullets and create new fleet.
                self.bullets.empty()
                self._create_fleet()     
    def _update_aliens(self):
            """Update the positions of all aliens in the fleet."""
            self._check_fleet_edges()
            self.aliens.update()
            
            # Look for alien-ship collisions.
            if pygame.sprite.spritecollideany(self.ship, self.aliens):
                self._ship_hit()     
            # Look for aliens hitting the bottom of the screen.
            self._check_aliens_bottom()           
    def _check_aliens_bottom(self):
        """Check if any aliens have reached the bottom of the screen."""
        screen_rect = self.screen.get_rect()
        for alien in self.aliens.sprites():
             if alien.rect.bottom >= screen_rect.bottom:
                # Treat this the same as if the ship got hit.
                self._ship_hit()
                break

    def _fire_bullet(self):
            """Create a new bullet and add it to the bullets group."""
            if len(self.bullets) < self.settings.bullets_allowed: #only 3 bullet come out of the ship
                    new_bullet = Bullet(self)
                    self.bullets.add(new_bullet)                 


    def _check_fleet_edges(self):
        """Respond appropriately if any aliens have reached an edge."""
        for alien in self.aliens.sprites():
            if alien.check_edges():
                self._change_fleet_direction()
                break   

    def _change_fleet_direction(self):
        """Drop the entire fleet and change the fleet's direction."""
        for alien in self.aliens.sprites():
             alien.rect.y += self.settings.fleet_drop_speed
        self.settings.fleet_direction *= -1


            
    def _create_fleet(self):
        """Create the fleet of aliens."""
        # Make an alien.
        alien = Alien(self)
        # alien_width = alien.rect.width
        alien_width, alien_height = alien.rect.size
        available_space_x = self.settings.screen_width - (2 * alien_width)
        number_aliens_x = available_space_x // (2 * alien_width)
       # Determine the number of rows of aliens that fit on the screen.
        ship_height = self.ship.rect.height
        available_space_y = (self.settings.screen_height -
                                (3 * alien_height) - ship_height)
        number_rows = available_space_y // (2 * alien_height)

        # Create the first row of aliens.
        for row_number in range(number_rows):
            for alien_number in range(number_aliens_x):
                # Create an alien and place it in the row.
                 self._create_alien(alien_number ,row_number)   

    def _create_alien (self ,  alien_number , row_number):
        """Create an alien and place it in the row."""
        alien = Alien(self)
        alien_width, alien_height = alien.rect.size
        
        alien_width = alien.rect.width
        alien.x = alien_width + 2 * alien_width * alien_number
        alien.rect.x = alien.x
        alien.rect.y = alien.rect.height + 2 * alien.rect.height * row_number
        self.aliens.add(alien)
         


    def _update_screen(self):
            #Redraw the screen during each pass through the loop.
            self.screen.fill(self.settings.bg_color)
            self.ship.blitme()
            for bullet in self.bullets.sprites():
                 bullet.draw_bullet()
            self.aliens.draw(self.screen)
            # Make the most recently drawn screen visible.
            pygame.display.flip()

if __name__ == '__main__':
    # Make a game instance, and run the game.
    ai = AlienInvasion()
    ai.run_game()

         