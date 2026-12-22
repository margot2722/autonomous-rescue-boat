# Autonomous rescue boat

A small boat that looks for a red target in a pool, steers to it on its own and could bring a float to a
swimmer in trouble. I built it from scratch in 2023–2024, for my engineering school entrance project (TIPE).

![The boat steers to the target](images/pool_test.gif)

*Real pool test, 2024. The red circle was added on the pictures to hide the person holding the target.*

## How it works
1. A **camera** takes a picture.
2. A **Raspberry Pi** finds the target by its colour and computes its centre.
3. It turns that into an **angle**: how far left or right the target is.
4. A **servo** turns the rudder, a brushless **motor** pushes the boat, and it starts again.

## How I built it
| In the pool | Hull | Electronics | Rudder and motor |
|---|---|---|---|
| ![boat](images/boat.jpg) | ![hull](images/hull.jpg) | ![electronics](images/electronics.jpg) | ![rudder](images/rudder_and_motor.jpg) |

- **Hull:** a catamaran in foam, wood and aluminium, made to carry about 3 kg. I first wanted a single
  hull, but the electronics are safer from water on a catamaran.
- **Rudder:** drawn in SolidWorks and 3D printed.
- **Power:** one battery for the motor and a separate one for the Raspberry Pi.

## Pool tests
What I wanted, and what my 2024 report says:

| Goal | Result |
|---|---|
| Floats and stays stable | Yes |
| Faster than 1 m/s | Yes |
| Reaches the target | Yes, but harder from far away |
| Analyses an image in less than 1 second | Yes |

## What went wrong
- The part that holds the rudder broke during the tests. I drew and printed a new one.
- The motor and the Raspberry Pi first shared one battery. One fault could have destroyed everything, so I
  separated them.
- The boat had trouble with targets that were far away.

## The code
- [`original/boat_2024.py`](original/boat_2024.py): my 2024 program. The file was lost, so it was copied by
  hand from the screenshots in my slides.
- [`steering.py`](steering.py) and [`boat.py`](boat.py): a cleaner version, written in 2026 with help from
  Claude (AI). It looks for pixels that are really red, not just different from the average. **It was never
  tested on the real boat**, which I no longer have.
- [`simulate.py`](simulate.py): a small simulated pool to test the new version.
- [`compare_speed.py`](compare_speed.py): the old method against numpy.

**Faster with numpy.** In 2024 my code went through the image pixel by pixel. numpy does the whole image at
once. Same method, same image, same result, measured on a computer (a Raspberry Pi is slower):

| Version | Time for one image |
|---|---|
| 2024, with loops | about 800 ms |
| Same method, with numpy | about 8 ms, **100 times faster** |

A faster answer means the boat can correct its direction more often. Run `python compare_speed.py` to check.

In the simulation, the new version reaches the target in 50 trips out of 50 at 5, 10, 15 and 20 m, even when
the target is out of sight at the start. A real pool is harder: light changes, and other red objects can
fool it.

![Simulated trips](images/simulation.png)

```bash
pip install numpy matplotlib
python simulate.py
```
