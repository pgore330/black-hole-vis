#!/usr/bin/env python3
"""
Fast Black Hole Visualization
Uses analytical approximations instead of ray tracing for quick rendering
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle

def create_fast_black_hole(size=1000):
    """
    Create a fast black hole visualization using analytical approach
    """
    # Create coordinate grid
    x = np.linspace(-10, 10, size)
    y = np.linspace(-10, 10, size)
    X, Y = np.meshgrid(x, y)

    # Distance from center
    R = np.sqrt(X**2 + Y**2)
    theta = np.arctan2(Y, X)

    # Initialize image
    image = np.zeros((size, size, 3))

    # Black hole parameters
    bh_radius = 1.5
    disk_inner = 3.0
    disk_outer = 9.0
    inclination = np.pi / 3.5

    # Create the accretion disk with gravitational lensing approximation
    # The disk appears warped due to light bending

    # Calculate z-coordinate for disk (tilted)
    z_disk_offset = R * np.sin(theta) * np.sin(inclination) * 0.3

    # Primary disk (front side)
    in_disk_primary = (R >= disk_inner) & (R <= disk_outer) & (np.abs(z_disk_offset) < 1.5)

    # Secondary disk (back side, visible due to lensing)
    # This creates the characteristic "over and under" appearance
    lensing_factor = np.exp(-R / 5.0)
    z_disk_lensed = R * np.sin(theta + np.pi) * np.sin(inclination) * 0.3
    in_disk_secondary = (R >= disk_inner * 1.1) & (R <= disk_outer * 0.9) & (np.abs(z_disk_lensed) < 1.0)

    # Temperature-based coloring
    def get_temperature_color(r):
        """Return RGB color based on temperature (distance from black hole)"""
        normalized = (r - disk_inner) / (disk_outer - disk_inner)

        if normalized < 0.3:
            # Hot inner - blue white
            return np.array([1.0, 0.95, 0.8])
        elif normalized < 0.6:
            # Medium - yellow orange
            return np.array([1.0, 0.7, 0.3])
        else:
            # Cool outer - red orange
            return np.array([1.0, 0.45, 0.15])

    # Apply colors to primary disk
    for i in range(size):
        for j in range(size):
            if in_disk_primary[i, j]:
                r = R[i, j]
                color = get_temperature_color(r)

                # Add doppler shift (brighter on approaching side)
                doppler = np.cos(theta[i, j]) * 0.3 + 1.0

                # Add radial falloff
                normalized_r = (r - disk_inner) / (disk_outer - disk_inner)
                intensity = (1.0 - normalized_r**0.5) * 1.5 * doppler

                # Add turbulence
                turbulence = np.sin(theta[i, j] * 5 + r * 3) * 0.15 + 1.0
                intensity *= turbulence

                image[i, j] = color * intensity

    # Apply colors to secondary disk (dimmer due to lensing)
    for i in range(size):
        for j in range(size):
            if in_disk_secondary[i, j] and not in_disk_primary[i, j]:
                r = R[i, j]
                color = get_temperature_color(r)

                # Secondary disk is dimmer
                doppler = np.cos(theta[i, j] + np.pi) * 0.2 + 0.6
                normalized_r = (r - disk_inner) / (disk_outer - disk_inner)
                intensity = (1.0 - normalized_r**0.5) * 0.8 * doppler

                turbulence = np.sin(theta[i, j] * 5 + r * 3 + np.pi) * 0.1 + 0.9
                intensity *= turbulence

                image[i, j] = color * intensity * 0.6

    # Add gravitational lensing glow
    glow_mask = (R > bh_radius * 1.0) & (R < disk_inner)
    for i in range(size):
        for j in range(size):
            if glow_mask[i, j]:
                r = R[i, j]
                glow_intensity = np.exp(-(r - bh_radius) / 1.5) * 0.4
                image[i, j] = np.array([1.0, 0.8, 0.5]) * glow_intensity

    # Event horizon (black circle)
    event_horizon = R < bh_radius
    image[event_horizon] = [0, 0, 0]

    # Add subtle background
    background = R > disk_outer
    image[background] = [0.01, 0.01, 0.03]

    # Apply bloom effect to bright regions
    try:
        from scipy.ndimage import gaussian_filter
        bright_mask = np.mean(image, axis=2) > 0.6
        glow = np.zeros_like(image)
        glow[bright_mask] = image[bright_mask] * 0.4

        for i in range(3):
            glow[:,:,i] = gaussian_filter(glow[:,:,i], sigma=10)

        image = np.clip(image + glow, 0, 1)
    except ImportError:
        pass

    return np.clip(image, 0, 1)


def main():
    print("=" * 60)
    print("FAST BLACK HOLE VISUALIZATION")
    print("=" * 60)
    print()
    print("Rendering... this should only take a few seconds...")

    # Create the visualization
    # size: 800 = fast, 1200 = good quality, 2000 = high quality
    image = create_fast_black_hole(size=1200)

    print("Rendering complete!")
    print()

    # Display
    fig, ax = plt.subplots(figsize=(10, 10), facecolor='black')
    ax.imshow(image, extent=[-10, 10, -10, 10])
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_title('Black Hole with Accretion Disk', color='white', fontsize=16, pad=20)

    plt.tight_layout()

    # Save
    output_file = 'blackhole_fast_render.png'
    plt.savefig(output_file, dpi=150, bbox_inches='tight',
                facecolor='black', edgecolor='none')
    print(f"Image saved as: {output_file}")

    plt.show()


if __name__ == "__main__":
    main()
