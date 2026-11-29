import math
def calculate_ground_contact(t, dt, z, v, thrust, mass, ignition_time=None, optional=False):
    g = 1.62
    braking_acceleration = thrust / mass - g

    if optional and ignition_time is None:
        if v != 0:
            raise ValueError("Automatic ignition assumes release from rest.")
        if braking_acceleration <= 0:
            raise ValueError("Thrust must exceed lunar weight to brake.")
        fall_time = math.sqrt(2 * z * braking_acceleration /
                         (g * (braking_acceleration + g)))
        ignition_time = t + fall_time
        print(f"Ignition at {ignition_time:.3f} s")

    while z > 0:
        if ignition_time is None or t < ignition_time:
            a = -g
            step_dt = dt
            if ignition_time is not None:
                step_dt = min(dt, ignition_time - t)
        else:
            a = braking_acceleration
            step_dt = dt

        # If braking brings v to zero during this step, stop at that instant.
        stops_descending = a > 0 and v <= 0 and v + a * step_dt >= 0
        if stops_descending:
            step_dt = -v / a

        z_next = z + v * step_dt + 0.5 * a * step_dt**2

        if z_next <= 0:
            # Solve z + v*tau + 0.5*a*tau² = 0 for time to contact.
            # tau: seconds from the start of this step until touchdown
            tau = 2 * z / (math.sqrt(max(0.0, v**2 - 2 * a * z)) - v)
            return "Ground contact", t + tau, 0.0, v + a * tau

        t += step_dt
        z = z_next
        v += a * step_dt

        if stops_descending:
            # Floating-point rounding can leave z a tiny positive number,so the function may report "Stopped descending above ground"
            if z <= 1e-6:
                return "Ground contact", t, 0.0, 0.0
            return "Stopped descending above ground", t, z, 0.0


