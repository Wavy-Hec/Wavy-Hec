<a href="https://github.com/Wavy-Hec/taekwondo-g1">
<picture>
<source media="(prefers-reduced-motion: reduce)" srcset="strips/kick.webp">
<source type="image/avif" srcset="strips/kick.avif">
<img src="strips/kick.webp" width="100%" alt="A humanoid robot does a jumping spin kick, in six moments next to each other. An orange line follows its foot from the ground, over its head and back down.">
</picture>
</a>
<a href="https://github.com/Wavy-Hec/taekwondo-g1#step-5-a-sparring-drill">
<picture>
<source media="(prefers-reduced-motion: reduce)" srcset="strips/sparring.webp">
<source type="image/avif" srcset="strips/sparring.avif">
<img src="strips/sparring.webp" width="100%" alt="Two humanoid robots in three pictures, one with a blue vest and one with a red one. Blue does a front kick, red answers with an axe kick, and they bow. Blue and red lines follow their feet.">
</picture>
</a>

**[Taekwondo G1](https://github.com/Wavy-Hec/taekwondo-g1)**<br>
I do taekwondo, so I'm teaching it to a humanoid, in simulation. At first it fell in all 1,000 tries, because in the recording it learned from, the jump floats. I gave the jump real gravity, and it learned to land. Now one policy does a whole routine, from the bow to the backflip, and finishes 994 of 1,000 tries. Two of them also do a sparring drill. Both know what comes, so it isn't a fight. Next, they learn to spar freely.

Hi, I'm Hector. I graduated from UTRGV with a master's in computer science. Most of my work is reinforcement learning for robots, and using vision-language models to tell them where to go.

I interned at the Air Force Research Laboratory last summer on multi-camera video, and I'm still working on that project in collaboration with the SWARM Lab at UT Austin. I was also at Idaho National Laboratory for about a year, using autoencoders to clean up smart-grid signals. At UTRGV I co-taught intro CS and was a TA for image processing.

I'm looking for a full-time job in robotics or machine learning, and I'm open to PhD opportunities too. Email is the best way to reach me.

[Portfolio](https://wavy-hec.github.io/PortfolioWebsite/) | [Resume](https://wavy-hec.github.io/PortfolioWebsite/#resume) | [LinkedIn](https://linkedin.com/in/hector-lugo-3rd) | [Google Scholar](https://scholar.google.com/citations?user=Z-sAdqMAAAAJ&hl=en) | [hlugo576@gmail.com](mailto:hlugo576@gmail.com)

## Projects

The pictures are black and white, except for what the computer sees or draws.

<a href="https://github.com/Wavy-Hec/drone-search-rescue">
<picture>
<source media="(prefers-reduced-motion: reduce)" srcset="strips/drone.webp">
<source type="image/avif" srcset="strips/drone.avif">
<img src="strips/drone.webp" width="100%" alt="Left: a drone flies over hills and rubble, with a net of laser dots on the ground. Right: a four-legged robot walks up to a person who lies on the ground.">
</picture>
</a>

**[Drone search and rescue](https://github.com/Wavy-Hec/drone-search-rescue)**<br>
A drone maps a disaster site in Isaac Sim and marks the people it finds. Then a four-legged robot walks over the rubble to one of them. I trained the flying and the walking with reinforcement learning.

<a href="https://github.com/Wavy-Hec/drone-search-rescue#inside-search-a-building">
<picture>
<source media="(prefers-reduced-motion: reduce)" srcset="strips/inside.webp">
<source type="image/avif" srcset="strips/inside.avif">
<img src="strips/inside.webp" width="100%" alt="The robot walks up to three people who sit on the floor of a room. Its camera puts a red box around each of them, and its map of the building shows the rooms, the way it came and three red dots.">
</picture>
</a>

Inside a building there is no GPS. The robot explores it on its own, looks for people, and draws its map while it walks. I wrote the SLAM and the explorer in C++ from scratch.

<br>
<a href="https://github.com/Wavy-Hec/Second-Look">
<picture>
<source media="(prefers-reduced-motion: reduce)" srcset="strips/chair.webp">
<source type="image/avif" srcset="strips/chair.avif">
<img src="strips/chair.webp" width="100%" alt="A robot dog walks around a cardboard box to a chair. Next to it are the robot's view, with a yellow box around the chair and white ones around the rest, and a small map with the way it takes.">
</picture>
</a>

**[Second Look](https://github.com/Wavy-Hec/Second-Look)**<br>
A vision-language model steers a robot dog. It draws a box around the chair and around what's in the way, and the robot goes by those boxes. This grew out of our ICMLA paper. Next I'm testing if a robot's old notes can stop it from seeing what's in front of it.

<br>
<a href="https://github.com/Wavy-Hec/ObjectDetection">
<picture>
<source media="(prefers-reduced-motion: reduce)" srcset="strips/cars.webp">
<source type="image/avif" srcset="strips/cars.avif">
<img src="strips/cars.webp" width="100%" alt="A highway from above. Every car near the camera has a white box, which turns yellow when the car crosses one of two yellow lines.">
</picture>
</a>

**[FlowCount](https://github.com/Wavy-Hec/ObjectDetection)**<br>
Counts traffic in a video or from a live camera, and measures how fast it drives. On city recordings I kept for checking, my tracker missed 117 of 1,365 crossings. With the same detector, ByteTrack missed 168.<br>
<sub>Video: a traffic camera of [Caltrans](https://dot.ca.gov/conditions-of-use), cropped and in black and white</sub>

<br>
<a href="https://github.com/Wavy-Hec/microduck-training">
<picture>
<source media="(prefers-reduced-motion: reduce)" srcset="strips/duck.webp">
<source type="image/avif" srcset="strips/duck.avif">
<img src="strips/duck.webp" width="100%" alt="Left: five small two-legged robots on a start line, twice. Above, the two slowest stay where they are. Below, only the slowest one does. Right: the robot bends down, takes a stick in its beak and stands up with it.">
</picture>
</a>

**[Microduck](https://github.com/Wavy-Hec/microduck-training)**<br>
A 25 cm robot that would rather stand still than walk slowly. I added a reward for slow starts, and more practice at them. Told to walk at 0.10 m/s, 64 of 64 start now. After the normal training, above in the clip, it was 2 of 64. It also learned to pick up a stick.<br>
<sub>The robot is by Pollen Robotics and Hugging Face. Its [3D model](https://github.com/pollen-robotics/microduck_rl) is [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).</sub>

<br>
<a href="https://github.com/Wavy-Hec/poker-rl"><picture><source media="(prefers-reduced-motion: reduce)" srcset="strips/poker.webp"><source type="image/avif" srcset="strips/poker.avif"><img src="strips/poker.webp" width="33.3%" alt="A hand of poker against the bots. The cards come out one by one, and the hearts and diamonds are red."></picture></a><a href="https://github.com/Wavy-Hec/zero-to-checkmate"><picture><source media="(prefers-reduced-motion: reduce)" srcset="strips/chess.webp"><source type="image/avif" srcset="strips/chess.avif"><img src="strips/chess.webp" width="33.3%" alt="A game of 5 by 5 chess against the network. After every reply, a printout shows what it was thinking."></picture></a><a href="https://github.com/Wavy-Hec/fighters-that-talk"><picture><source media="(prefers-reduced-motion: reduce)" srcset="strips/fighters.webp"><source type="image/avif" srcset="strips/fighters.avif"><img src="strips/fighters.webp" width="33.3%" alt="An arena from above, with a red and a blue fighter and what each of them can see."></picture></a>

- **[Poker RL](https://github.com/Wavy-Hec/poker-rl)**: six-player hold'em against bots that learned by playing older versions of themselves. [Play them](https://poker-rl.vercel.app).
- **[Zero to Checkmate](https://github.com/Wavy-Hec/zero-to-checkmate)**: chess against a network that learned by playing itself. It prints what it was thinking. I also trained my own for full chess. After 12 hours it plays at about 1,800 on Stockfish's scale.
- **[Fighters That Talk](https://github.com/Wavy-Hec/fighters-that-talk)**: two players share one fighter in Doom. One sees, the other shoots, and all they have is seven words. Against teams that never talk, they won 68% of the matches.

<br>
<a href="https://github.com/Wavy-Hec/planet.txt">
<picture>
<source media="(prefers-reduced-motion: reduce)" srcset="strips/planet.webp">
<source type="image/avif" srcset="strips/planet.avif">
<img src="strips/planet.webp" width="100%" alt="A ship like a bird dives from orbit past a planet's ring, down to its sea and islands. Everything is drawn in text characters, and in color.">
</picture>
</a>

**[planet.txt](https://github.com/Wavy-Hec/planet.txt)**<br>
A planet made of text that you can land on, walk around and ride across. The computer drew all of it, so it's all in color. [Go there](https://wavy-hec.github.io/planet.txt/).

I also made [an NBA forecast](https://wavy-hec.github.io/PortfolioWebsite/#work/fullcourt) that updates itself every day, [an app](https://wavy-hec.github.io/PortfolioWebsite/#work/every-issue) that knows your comic from its barcode, and [a Linux desktop](https://wavy-hec.github.io/PortfolioWebsite/#work/desktop) that works like a game console. My thesis project is [MultiCam](https://github.com/Wavy-Hec/MultiCam), which tests how well vision-language models answer questions that need more than one camera.

## Papers

- [Vision-Language Guided Quadruped Navigation with Reinforcement Learning Control](https://wavy-hec.github.io/PortfolioWebsite/papers/lugo-icmla-2026.pdf), ICMLA 2026
- [Personalized Chemotherapy Dosing Through Offline Reinforcement Learning](https://link.springer.com/chapter/10.1007/978-981-96-6429-0_39), ICICT 2025 (first author)
- [Offline Reinforcement Learning Approaches for Safe and Effective Smart Grid Control](https://par.nsf.gov/servlets/purl/10673002), ICICT 2025
- [Spectral Clustering in Railway Crossing Accidents Analysis](https://scholarworks.utrgv.edu/me_fac/354/), Joint Rail Conference 2024 ([code](https://github.com/Wavy-Hec/railway-accident-clustering))

When I'm not working I do taekwondo and go hiking.
