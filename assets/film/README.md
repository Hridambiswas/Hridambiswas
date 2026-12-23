The film on the profile page. The room is made up. The recovery attack is a simple one that runs for real, and the percentage on screen is its result.

```bash
python3 room.py
gcc -O3 -march=native -ffast-math attack.c -o attack -lm && ./attack 60 .05 | tee stats.txt
gcc -O3 -march=native -ffast-math render.c -o render -lm && ./render
python3 post.py film.webp 36
```
