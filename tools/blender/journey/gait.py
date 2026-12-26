"""How the explorer walks: joint positions for any moment of the stride.

Pure arithmetic, so it can be tested without Blender. The explorer faces +y, left is -x,
and the ground is z = 0. Positions are relative to a point on the ground that moves forward
at walking speed, so whatever is planted on the ground moves back at exactly that speed.
"""
import math

CYCLE = 24  # frames for two steps
STEP_FRAMES = 12
STEP = 0.64  # metres
THIGH, SHIN, UPPER_ARM, FOREARM = 0.425, 0.415, 0.29, 0.265
HOLDS = ("plain", "lantern", "phone")

STRIDE = 2 * STEP
# The parts of one foot's cycle, as fractions: heel down, flat, heel lifting, toe off, swing.
FLAT, HEEL_OFF, TOE_OFF = 0.07, 0.36, 0.62
STRIKE_PITCH, PUSH_PITCH = math.radians(18), math.radians(-56)
# Frame 0 is the moment the front foot is flat and the back foot is on its toe: it reads as standing.
START = 0.07
HEEL, BALL, TOE = (-0.075, -0.09), (0.125, -0.09), 0.08  # heel and ball from the ankle; toe from the ball
HEEL_Y = 0.255 + START * STRIDE * 0.35  # where the heel lands, ahead of the hips
FOOT_X, HIP_X, SHOULDER_X = 0.085, 0.095, 0.18


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def turn(point, angle):
    """Rotate (forward, up) by a pitch angle; positive lifts the toe."""
    y, z = point
    return y * math.cos(angle) - z * math.sin(angle), y * math.sin(angle) + z * math.cos(angle)


def planted_foot(phase):
    """Ankle (forward, up) and pitch while some of the foot is on the ground."""
    if phase < HEEL_OFF:
        pitch = STRIKE_PITCH * (1 - smooth(phase / FLAT))
        pivot, arm = HEEL_Y - STRIDE * phase, HEEL
    else:
        pitch = PUSH_PITCH * smooth((phase - HEEL_OFF) / (TOE_OFF - HEEL_OFF) * 0.86) / smooth(0.86)
        pivot, arm = HEEL_Y + BALL[0] - HEEL[0] - STRIDE * phase, BALL
    dy, dz = turn(arm, pitch)
    return pivot - dy, -dz, pitch


def hermite(a, va, b, vb, t):
    t2, t3 = t * t, t * t * t
    return (2 * t3 - 3 * t2 + 1) * a + (t3 - 2 * t2 + t) * va + (3 * t2 - 2 * t3) * b + (t3 - t2) * vb


def foot(phase):
    """Ankle (forward, up), foot pitch, and the toe's own pitch."""
    phase %= 1.0
    if phase <= TOE_OFF:
        y, z, pitch = planted_foot(phase)
        return y, z, pitch, max(0.0, pitch)
    span, e = 1 - TOE_OFF, 1e-4
    t = (phase - TOE_OFF) / span
    leave, before = planted_foot(TOE_OFF), planted_foot(TOE_OFF - e)
    land, after = planted_foot(0.0), planted_foot(e)
    values = []
    for i in range(3):
        va, vb = (leave[i] - before[i]) / e * span, (after[i] - land[i]) / e * span
        values.append(hermite(leave[i], va, land[i], vb, t))
    y, z, pitch = values
    z += 0.035 * math.sin(math.pi * t) ** 2  # clear the ground on the way through
    ball_up = max(0.0, z + turn(BALL, pitch)[1])
    lowest = -math.asin(min(1.0, ball_up / TOE))  # the toe may point down only as far as the ground
    return y, z, pitch, max(lowest, pitch * smooth(t / 0.4))


def add(a, b, scale=1.0):
    return tuple(p + q * scale for p, q in zip(a, b))


def unit(v):
    length = math.sqrt(sum(c * c for c in v))
    return tuple(c / length for c in v)


def rotate_x(v, angle):
    """Swing a vector forwards (positive) about the left-right axis."""
    x, y, z = v
    return x, y * math.cos(angle) - z * math.sin(angle), y * math.sin(angle) + z * math.cos(angle)


def knee_between(hip, ankle):
    """The knee, bent forwards, for bones of fixed length."""
    d = add(ankle, hip, -1)
    reach = math.sqrt(sum(c * c for c in d))
    if reach >= THIGH + SHIN:
        raise ValueError(f"leg cannot reach: {reach:.3f}")
    along = (THIGH**2 - SHIN**2 + reach**2) / (2 * reach)
    out = math.sqrt(max(0.0, THIGH**2 - along**2))
    axis = unit(d)
    forward = add((0, 1, 0), axis, -axis[1])
    return add(add(hip, axis, along), unit(forward), out)


def arm(shoulder, side, hold, swing):
    """Elbow and wrist. `swing` runs from -1 (back) to 1 (forward)."""
    s = 1 if side == "r" else -1
    if side == "r" and hold == "lantern":
        upper, lower, amount = (0.10, 0.0, -0.265), (0.05, 0.19, -0.18), 3
    elif side == "r" and hold == "phone":
        upper, lower, amount = (0.165, 0.06, -0.21), (0.075, 0.18, 0.21), 1.5
    else:
        bend = math.radians(20 + 9 * swing)
        upper, lower, amount = (s * 0.075, 0.0, -0.28), rotate_x((s * 0.012, 0.0, -0.26), bend), 19
    angle = math.radians(amount * swing)
    elbow = add(shoulder, unit(rotate_x(upper, angle)), UPPER_ARM)
    return elbow, add(elbow, unit(rotate_x(lower, angle)), FOREARM)


def build(hold, height, sway, yaw, roll, twist, swing, feet):
    if hold not in HOLDS:
        raise ValueError(hold)
    lean = 0.085  # forward lean under the pack, metres a metre
    at = lambda x, z: (sway * (1 - x * 0.35) if x else sway, lean * (z - 0.90), height - 0.90 + z)
    pose = {
        "pelvis": at(0, 0.95), "waist": at(0.3, 1.12), "chest": at(0.6, 1.33),
        "neck": at(1, 1.50), "head": at(1, 1.60), "top": at(1, 1.72),
    }
    for side, s in (("l", -1), ("r", 1)):
        ankle_y, ankle_z, pitch, toe_pitch = feet[side]
        hip = (sway + s * HIP_X, -s * yaw, height - s * roll)
        ankle = (s * FOOT_X, ankle_y, ankle_z)
        ball = add(ankle, (0, *turn(BALL, pitch)))
        shoulder = add(pose["chest"], (s * SHOULDER_X, s * twist, 0.10))
        elbow, wrist = arm(shoulder, side, hold, -s * swing)
        pose.update({
            f"hip_{side}": hip, f"knee_{side}": knee_between(hip, ankle), f"ankle_{side}": ankle,
            f"heel_{side}": add(ankle, (0, *turn(HEEL, pitch))), f"ball_{side}": ball,
            f"toe_{side}": add(ball, (0, TOE * math.cos(toe_pitch), TOE * math.sin(toe_pitch))),
            f"shoulder_{side}": shoulder, f"elbow_{side}": elbow, f"wrist_{side}": wrist,
        })
    return pose


def phase_of(frame, side):
    return (frame / CYCLE + START + (0.5 if side == "r" else 0.0)) % 1.0


def planted(frame, side):
    """Which parts of a foot are held by the ground."""
    phase = phase_of(frame, side)
    if phase < FLAT:
        return {"heel"}
    if phase <= HEEL_OFF:
        return {"heel", "ball"}
    return {"ball"} if phase <= TOE_OFF else set()


def pose(frame, hold="plain"):
    """Every joint at one moment of the walk."""
    phase = phase_of(frame, "l")
    a = 2 * math.pi * phase
    stance = math.sin(a - 0.3)  # +1 with the weight on the left foot
    return build(
        hold,
        height=0.886 - 0.017 * math.cos(2 * a - 0.35),
        sway=-0.018 * stance,
        yaw=0.028 * math.cos(a),
        roll=0.010 * stance,
        twist=0.030 * math.cos(a),
        swing=-math.cos(a),
        feet={side: foot(phase_of(frame, side)) for side in "lr"},
    )


def stand(hold="plain"):
    """Standing still with the feet together: the pose the clothes are fitted on."""
    return build(hold, 0.90, 0, 0, 0, 0, 0, {side: (0.0, 0.09, 0.0, 0.0) for side in "lr"})
