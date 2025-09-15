import os
from PIL import Image

# Define directories
input_dir = 'images'
output_dir = 'output'
target_width = 800

# Create output directory if it doesn't exist
if not os.path.exists(output_dir):
    os.makedirs(output_dir)

# Process each file in the input directory
for filename in os.listdir(input_dir):
    # Check if the file is an image
    if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
        try:
            img_path = os.path.join(input_dir, filename)
            with Image.open(img_path) as img:
                # Calculate new height to maintain aspect ratio
                width_percent = (target_width / float(img.size[0]))
                target_height = int((float(img.size[1]) * float(width_percent)))

                # Resize the image
                resized_img = img.resize((target_width, target_height), Image.Resampling.LANCZOS)

                # Save the new image
                new_filepath = os.path.join(output_dir, filename)
                resized_img.save(new_filepath)
                print(f"Resized {filename} and saved to {new_filepath}")
        except Exception as e:
            print(f"Could not process {filename}: {e}")

print("Image resizing complete.")
