# Rocket Arena 3D

A 3D car-soccer game built with Python, PyOpenGL and GLUT. Drive a car, boost,
jump and ram your way to knock the ball into the opponent's goal before the
90-second timer runs out.

Course project for **CSE423: Computer Graphics**, BRAC University.

![Gameplay](screenshots/gameplay.gif)

## Features

- 1v1 match against an AI opponent with defend / chase / attack / recover states
- Three car types: Balanced, Speedster and Tank, each with different speed,
  handling, hit power and HP
- Boost meter, jumping, and a ram attack with a cooldown
- Car health and damage from collisions, ramming and walls, with respawn
- Ball physics: gravity, bounce, friction and car-ball hit impulses
- Three arena themes: Classic Stadium, Industrial Arena and Neon Arena
- Attack and Goalkeeper play modes
- Third-person smooth follow camera
- HUD with score, timer, HP and boost bars, and a top-down radar
- Particle effects on goals and boost trails behind cars
- Countdown, pause, goal celebration and match-over/restart states

## Controls

| Key / Input | Action |
|---|---|
| W / S | Accelerate / brake and reverse |
| A / D | Steer |
| Left / Right mouse button | Turn left / right |
| B | Boost |
| Space | Jump |
| Q | Ram |
| M | Toggle Attack / Goalkeeper mode |
| 1 / 2 / 3 | Speedster / Tank / Balanced car |
| Z | Switch arena |
| C | Toggle cheat mode |
| P | Pause |
| R | Restart |
| Esc | Quit |

## Getting Started

**Requirements:** Python 3.8+ (developed and tested on Python 3.13) and PyOpenGL. On Windows, GLUT also needs
`freeglut` available on your system.

```bash
git clone https://github.com/nishattasnimzannat/Rocket-Arena-3D.git
cd Rocket-Arena-3D
pip install -r requirements.txt
python main.py
```

## Team

- Zannat
- Abir
- Sanjana

## Tech Stack

Python, PyOpenGL (OpenGL / GLU / GLUT)