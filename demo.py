#!/usr/bin/env python3
"""
Quick demo - generates a small preview of the black hole
"""

import numpy as np
import matplotlib.pyplot as plt

def quick_demo():
    """Generate a quick low-res preview"""
    print("Generating quick preview...")

    size = 400  # Small size for speed
    x = np.linspace(-10, 10, size)
    y = np.linspace(-10, 10, size)
    X, Y = np.meshgrid(x, y)

    R = np.sqrt(X**2 + Y**2)
    theta = np.arctan2(Y, X)

    image = np.zeros((size, size, 3))

    # Parameters
    bh_radius = 1.5
    disk_inner = 3.0
    disk_outer = 9.0
    inclination = np.pi / 3.5

    # Calculate disk appearance
    z_offset = R * np.sin(theta) * np.sin(inclination) * 0.3

    # Primary disk
    in_disk = (R >= disk_inner) & (R <= disk_outer) & (np.abs(z_offset) < 1.5)

    # Secondary disk (lensed)
    z_offset_secondary = R * np.sin(theta + np.pi) * np.sin(inclination) * 0.3
    in_disk_secondary = (R >= disk_inner * 1.1) & (R <= disk_outer * 0.9) & (np.abs(z_offset_secondary) < 1.0)

    # Color the disks
    for i in range(size):
        for j in range(size):
            r = R[i, j]

            if in_disk[i, j]:
                # Temperature color
                normalized = (r - disk_inner) / (disk_outer - disk_inner)
                if normalized < 0.3:
                    color = np.array([1.0, 0.95, 0.8])
                elif normalized < 0.6:
                    color = np.array([1.0, 0.7, 0.3])
                else:
                    color = np.array([1.0, 0.45, 0.15])

                doppler = np.cos(theta[i, j]) * 0.3 + 1.0
                intensity = (1.0 - normalized**0.5) * 1.5 * doppler
                image[i, j] = color * intensity

            elif in_disk_secondary[i, j]:
                normalized = (r - disk_inner) / (disk_outer - disk_inner)
                if normalized < 0.3:
                    color = np.array([1.0, 0.95, 0.8])
                elif normalized < 0.6:
                    color = np.array([1.0, 0.7, 0.3])
                else:
                    color = np.array([1.0, 0.45, 0.15])

                doppler = np.cos(theta[i, j] + np.pi) * 0.2 + 0.6
                intensity = (1.0 - normalized**0.5) * 0.8 * doppler
                image[i, j] = color * intensity * 0.6

    # Event horizon
    event_horizon = R < bh_radius
    image[event_horizon] = [0, 0, 0]

    # Background
    background = R > disk_outer
    image[background] = [0.01, 0.01, 0.03]

    return np.clip(image, 0, 1)


if __name__ == "__main__":
    print("=" * 60)
    print("BLACK HOLE QUICK DEMO")
    print("=" * 60)
    print()

    image = quick_demo()

    print("Done!")
    print()
    print("Displaying preview...")
    print()
    print("For higher quality renders, run:")
    print("  • python blackhole_fast.py    (fast, good quality)")
    print("  • python blackhole.py         (ray traced, best quality)")
    print()

    plt.figure(figsize=(8, 8), facecolor='black')
    plt.imshow(image)
    plt.axis('off')
    plt.title('Black Hole Quick Preview', color='white', fontsize=14, pad=15)
    plt.tight_layout()
    plt.savefig('blackhole_preview.png', dpi=100, bbox_inches='tight',
                facecolor='black', edgecolor='none')
    plt.show()
