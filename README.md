# JengaCap: a machine that takes the caps off PET bottles

A PET bottle and its cap are different plastics and should be recycled apart. Our team of four built a machine that grips a bottle, unscrews the cap and lets go, as the first step of a reverse vending machine. It won **1st place among 16 teams and the HD Hyundai Grand Prize** at the SNU Mechatronics Design Contest in June 2025.

**My part:** I led the mechanical design in SolidWorks, mainly the jaws that hold the bottle by its neck, and helped set up the DC and servo motors. Teammates handled the circuit, the Arduino code and the testing.

| | |
|---|---|
| ![Finished prototype](images/prototype.jpg) | ![Jaws holding a bottle neck, with the cap gripper in front](images/gripper.jpg) |
| The finished machine. The bottle goes into the hole in the white gear. | Inside: the jaws hold the neck, and the black ring in front turns the cap. |

## How it works

```mermaid
flowchart LR
    A["IR sensor<br/>sees a bottle"] --> B["Jaws close<br/>on the neck"]
    B --> C["Rack comes in,<br/>cap is gripped"]
    C --> D["Pin locks,<br/>cap unscrews"]
    D --> E["Rack goes back,<br/>cap drops"]
    E --> F["Jaws open"]
```

There are two separate movements. One motor turns the cap gripper and does two jobs: while the pin is out it tightens the gripper on the cap, and once the pin locks, the same rotation unscrews it. A second motor, a continuous-rotation servo, drives the rack that moves the gripper back and forth.

## The problem testing found

The first jaws looked right in CAD and failed on a real bottle. Our tester saw that they were not holding the neck, so the bottle could turn along with the cap. That is the one thing the jaws must prevent: the torque that unscrews the cap has to be matched by friction at the neck. For $n$ jaws, each pressing with force $N$ at neck radius $r$:

```math
n\,\mu N r \ge T_\text{cap}
```

I reworked the grip dimensions, and the machine passed the retest.

## Where the time goes

The firmware runs on fixed delays, so the cycle time can be read straight from the code. `analysis/cycle_time.py` does that:

```math
t_\text{cycle} = \sum_i t_i = 26.25\ \text{s} \quad\Rightarrow\quad \frac{3600}{26.25} \approx 137\ \text{bottles per hour at most}
```

![Timing of one cycle](images/cycle_timing.png)

| Step | Time | Share |
|---|---|---|
| Jaws closing and opening | 12.00 s | 46% |
| Waiting between steps | 7.00 s | 27% |
| Cap drive | 6.50 s | 25% |
| Rack | 0.75 s | 3% |

The jaws are the bottleneck. If they moved twice as fast, the cycle would drop to 20.25 s and the ceiling would rise to 178 bottles per hour, 30% more.

## What I would change

- **Sense, don't wait.** With fixed delays, travel is speed times time, so a motor that slows down 10% also stops 10% short. A limit switch or a motor-current threshold would end each move when the grip is actually reached.
- **Measure the cap torque.** That would turn the friction condition above into a number, with a safety factor.

## Files

| File | What it does |
|---|---|
| `mecha_final_code.ino` | Full sequence used in the final |
| `mecha_jaw.ino`, `mecha_rack.ino` | Bench tests for the jaw motor and the rack servo |
| `analysis/cycle_time.py` | Reads the firmware and adds up the cycle time |
