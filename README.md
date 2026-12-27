<a href="https://wavy-hec.github.io/PortfolioWebsite/#work">
<picture>
<source media="(prefers-reduced-motion: reduce)" srcset="assets/banner-still.webp">
<img src="assets/banner.webp" width="100%" alt="Hector Lugo III. Robots, vision and games. A photo of me from behind at the edge of a canyon, redrawn at night in small squares of light. In the sky my projects are constellations that light up one by one: FlowCount, chess, drone rescue, VLM navigation, a kicking G1 humanoid, Fullcourt and planet.txt.">
</picture>
</a>

<sub>There are 1,293 stars, one for each commit I made in 2026 by Christmas morning.</sub>

[Portfolio](https://wavy-hec.github.io/PortfolioWebsite/) | [Resume](https://wavy-hec.github.io/PortfolioWebsite/#resume) | [LinkedIn](https://linkedin.com/in/hector-lugo-3rd) | [Google Scholar](https://scholar.google.com/citations?user=Z-sAdqMAAAAJ&hl=en) | [hlugo576@gmail.com](mailto:hlugo576@gmail.com)

Hi, I'm Hector. I graduated from UTRGV with a master's in computer science. Most of my work is reinforcement learning for robots, and using vision-language models to tell them where to go.

I interned at the Air Force Research Laboratory last summer on multi-camera video, and I'm still working on that project in collaboration with the SWARM Lab at UT Austin. I was also at Idaho National Laboratory for about a year, using autoencoders to clean up smart-grid signals. At UTRGV I co-taught intro CS and was a TA for image processing.

I'm looking for a full-time job in robotics or machine learning, and I'm open to PhD opportunities too. Email is the best way to reach me.

## Robots

<img src="clips/drone-search-rescue.webp" alt="Left: the drone flying over the rubble in Isaac Sim. Right: the robot dog walking up to a person the drone found.">

**[Drone search and rescue](https://github.com/Wavy-Hec/drone-search-rescue)**<br>
A drone flies over a disaster site in Isaac Sim, maps it and marks the people it finds. Then a robot dog walks out to one of them. I trained the flying and the walking with RL. The robot dog also explores buildings on its own, with a LiDAR SLAM and an explorer I wrote in C++. Finding people in them comes next.

<img src="clips/go2-camera.webp" width="400" alt="View from the Go2's camera as it walks past a couch and up to a chair">

**[VLM navigation](https://github.com/Wavy-Hec/VLM)**<br>
A vision-language model steers a simulated Go2 using only its camera. This was our ICMLA paper. The follow-up in this repo adds memory, so the robot can look for something that's out of view. The clip is what its camera sees on the way to a chair, with directions from the simulator instead of the VLM.

<img src="clips/microduck.webp" width="100%" alt="Seven Microducks on a start line, each told to walk at a different speed">

**[Microduck](https://github.com/Wavy-Hec/microduck-training)**<br>
A 25 cm robot duck that would rather stand still than walk slowly. I added a reward for slow starts, and a test that lines up 64 ducks at each of seven speeds. The full training runs are next.<br>
<sub>The robot is by Pollen Robotics and Hugging Face. Its [3D model](https://github.com/pollen-robotics/microduck_rl) is [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).</sub>

## Vision

**[MultiCam](https://github.com/Wavy-Hec/MultiCam)**<br>
My thesis project, which came out of the AFRL work. It tests how well vision-language models answer questions that need more than one camera.

<img src="clips/flowcount.webp" width="600" alt="A highway with every car in a white box. Two yellow lines count the cars that cross them, and a truck parked on the shoulder sets off a warning.">

**[FlowCount](https://github.com/Wavy-Hec/ObjectDetection)**<br>
Counts traffic in a video or from a live camera, and measures how fast it drives. On city recordings I kept for checking, my tracker missed 117 of 1,365 crossings. With the same detector, ByteTrack missed 168.<br>
<sub>Video: [SLICE dataset](https://www.nes.uni-due.de/wp-content/data/slice/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), cut and made smaller</sub>

## Games

<a href="https://github.com/Wavy-Hec/poker-rl"><img src="clips/poker.webp" width="32%" alt="A hand against the trained bots"></a>
<a href="https://github.com/Wavy-Hec/planet.txt"><img src="clips/planet.webp" width="32%" alt="Diving from orbit past a planet's ring and down to an island, all in text characters"></a>
<a href="https://github.com/Wavy-Hec/zero-to-checkmate"><img src="clips/chess.webp" width="32%" alt="A game of 5 by 5 chess against the network. After every reply, a printout shows what it was thinking"></a>

- **[Poker RL](https://github.com/Wavy-Hec/poker-rl)**: six-player hold'em against bots that learned by playing older versions of themselves. [Play them](https://wavy-hec.github.io/PortfolioWebsite/poker/).
- **[planet.txt](https://github.com/Wavy-Hec/planet.txt)**: a planet made of text that you can land on, walk around and ride across. [Go there](https://wavy-hec.github.io/planet.txt/).
- **[Zero to Checkmate](https://github.com/Wavy-Hec/zero-to-checkmate)**: chess against a network that learned by playing itself. It prints what it was thinking.

## Also

[An NBA forecast](https://wavy-hec.github.io/PortfolioWebsite/#work/fullcourt) that updates itself every morning, [Doom and Pong players](https://wavy-hec.github.io/PortfolioWebsite/#work/fighters) that learn to talk to each other, [a humanoid](https://wavy-hec.github.io/PortfolioWebsite/#work/g1) that walks, with taekwondo next, [an app](https://wavy-hec.github.io/PortfolioWebsite/#work/every-issue) that knows your comic from its barcode, and [a Linux desktop](https://wavy-hec.github.io/PortfolioWebsite/#work/desktop) that works like a game console. You can [walk a robot dog](https://wavy-hec.github.io/PortfolioWebsite/#walk) past all of it on my portfolio.

## Papers

- [Vision-Language Guided Quadruped Navigation with Reinforcement Learning Control](https://wavy-hec.github.io/PortfolioWebsite/papers/lugo-icmla-2026.pdf), ICMLA 2026
- [Personalized Chemotherapy Dosing Through Offline Reinforcement Learning](https://link.springer.com/chapter/10.1007/978-981-96-6429-0_39), ICICT 2025 (first author)
- [Offline Reinforcement Learning Approaches for Safe and Effective Smart Grid Control](https://par.nsf.gov/servlets/purl/10673002), ICICT 2025
- [Spectral Clustering in Railway Crossing Accidents Analysis](https://scholarworks.utrgv.edu/me_fac/354/), Joint Rail Conference 2024 ([code](https://github.com/Wavy-Hec/railway-accident-clustering))

When I'm not working I do taekwondo and go hiking.
