#!/usr/bin/env python3
"""
Black Hole Visualization - Gargantua Style
Simulates gravitational lensing and accretion disk around a rotating black hole
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import time

class BlackHoleRenderer:
    def __init__(self, width=800, height=800):
        self.width = width
        self.height = height
        self.black_hole_radius = 1.0  # Schwarzschild radius
        self.disk_inner_radius = 3.0
        self.disk_outer_radius = 9.0
        self.inclination = np.pi / 3.5  # Viewing angle (similar to Interstellar)

    def schwarzschild_metric(self, r):
        """Calculate gravitational effects based on Schwarzschild metric"""
        rs = self.black_hole_radius
        if r <= rs:
            return 0
        return 1 - rs / r

    def ray_trace_point(self, x, y, camera_distance=20):
        """
        Simplified ray tracing to simulate light bending around black hole
        Returns color and intensity for a pixel
        """
        # Convert screen coordinates to world coordinates
        aspect = self.width / self.height
        world_x = (x / self.width - 0.5) * 2 * aspect * 10
        world_y = (y / self.height - 0.5) * 2 * 10

        # Ray direction (from camera toward the scene)
        ray_origin = np.array([0, 0, camera_distance])
        ray_dir = np.array([world_x, world_y, -camera_distance])
        ray_dir = ray_dir / np.linalg.norm(ray_dir)

        # Trace the ray with gravitational deflection
        pos = ray_origin.copy()
        step_size = 0.1
        max_steps = 500

        for step in range(max_steps):
            distance_from_center = np.linalg.norm(pos[:2])  # Distance in x-y plane

            # Check if ray hit the event horizon
            if distance_from_center < self.black_hole_radius * 1.5:
                return np.array([0, 0, 0])  # Black

            # Check intersection with accretion disk
            if abs(pos[2]) < 0.3:  # Disk thickness
                r = distance_from_center
                if self.disk_inner_radius < r < self.disk_outer_radius:
                    # Calculate disk color and intensity
                    return self.get_disk_color(r, pos)

            # Gravitational deflection
            if distance_from_center > 0.01:
                # Simplified gravitational bending
                gravity_strength = 3.0 * self.black_hole_radius**2 / (distance_from_center**3)
                deflection = -pos[:2] / distance_from_center * gravity_strength
                ray_dir[:2] += deflection * step_size
                ray_dir = ray_dir / np.linalg.norm(ray_dir)

            pos += ray_dir * step_size

            # Stop if ray goes too far
            if np.linalg.norm(pos) > 50:
                break

        return np.array([0.01, 0.01, 0.03])  # Dark blue background

    def get_disk_color(self, r, pos):
        """
        Calculate accretion disk color based on temperature and position
        Inner regions are hotter (blue-white), outer regions cooler (red-orange)
        """
        # Temperature gradient (inner is hotter)
        normalized_r = (r - self.disk_inner_radius) / (self.disk_outer_radius - self.disk_inner_radius)

        # Temperature-based color (blackbody radiation approximation)
        if normalized_r < 0.3:
            # Hot inner region - blue-white
            color = np.array([1.0, 0.95, 0.8])
            intensity = 1.0
        elif normalized_r < 0.6:
            # Medium region - yellow-orange
            color = np.array([1.0, 0.7, 0.3])
            intensity = 0.8
        else:
            # Cooler outer region - red-orange
            color = np.array([1.0, 0.4, 0.1])
            intensity = 0.6

        # Add some variation and doppler shift effect
        angle = np.arctan2(pos[1], pos[0])
        doppler = np.sin(angle) * 0.2  # Simplified doppler shift
        intensity *= (1.0 + doppler)

        # Radial falloff
        intensity *= (1.0 - normalized_r**0.5) * 1.5

        # Add turbulence
        turbulence = np.sin(angle * 5 + r * 2) * 0.1 + 1.0
        intensity *= turbulence

        return color * intensity * 1.5

    def render(self, resolution_factor=1.0):
        """
        Render the black hole image
        resolution_factor: 1.0 = full res, 0.5 = half res (faster)
        """
        width = int(self.width * resolution_factor)
        height = int(self.height * resolution_factor)

        print(f"Rendering {width}x{height} image...")
        print("This may take a minute...")

        image = np.zeros((height, width, 3))

        start_time = time.time()

        # Render each pixel
        for y in range(height):
            if y % 20 == 0:
                progress = (y / height) * 100
                elapsed = time.time() - start_time
                print(f"Progress: {progress:.1f}% ({elapsed:.1f}s)")

            for x in range(width):
                # Scale coordinates back to full resolution
                full_x = x / resolution_factor
                full_y = y / resolution_factor
                image[y, x] = self.ray_trace_point(full_x, full_y)

        elapsed = time.time() - start_time
        print(f"Rendering complete in {elapsed:.1f}s")

        return image

    def apply_post_processing(self, image):
        """Apply bloom and other effects"""
        # Clip values
        image = np.clip(image, 0, 1)

        # Add slight glow to bright areas
        bright_mask = np.mean(image, axis=2) > 0.5
        glow = np.zeros_like(image)
        glow[bright_mask] = image[bright_mask] * 0.3

        # Simple blur for glow effect (box blur)
        from scipy.ndimage import gaussian_filter
        try:
            for i in range(3):
                glow[:,:,i] = gaussian_filter(glow[:,:,i], sigma=5)
            image = np.clip(image + glow, 0, 1)
        except ImportError:
            pass  # Skip if scipy not available

        return image


def main():
    print("=" * 60)
    print("BLACK HOLE VISUALIZATION - Gargantua Style")
    print("=" * 60)
    print()

    # Create renderer
    renderer = BlackHoleRenderer(width=800, height=800)

    # Render at lower resolution for speed (increase for better quality)
    # 0.25 = fast preview, 0.5 = good quality, 1.0 = full quality
    resolution = 0.5

    print(f"Resolution factor: {resolution}")
    print()

    # Render the image
    image = renderer.render(resolution_factor=resolution)

    # Apply post-processing
    image = renderer.apply_post_processing(image)

    # Display the result
    plt.figure(figsize=(10, 10))
    plt.imshow(image)
    plt.axis('off')
    plt.title('Black Hole with Accretion Disk (Gargantua Style)',
              color='white', fontsize=14, pad=20)
    plt.tight_layout()

    # Save the image
    output_file = 'blackhole_render.png'
    plt.savefig(output_file, dpi=150, bbox_inches='tight',
                facecolor='black', edgecolor='none')
    print(f"\nImage saved as: {output_file}")

    plt.show()


if __name__ == "__main__":
    main()
