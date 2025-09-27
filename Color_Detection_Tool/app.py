import streamlit as st
import cv2
import numpy as np
from PIL import Image
import webcolors
import colorsys
from io import BytesIO

# Page configuration
st.set_page_config(
    page_title="🎨 Color Detection Tool",
    page_icon="🎨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'color_history' not in st.session_state:
    st.session_state.color_history = []

class ColorDetector:
    def __init__(self):
        self.color_map = {
            'Red': (255, 0, 0), 'Green': (0, 255, 0), 'Blue': (0, 0, 255),
            'Yellow': (255, 255, 0), 'Orange': (255, 165, 0), 'Purple': (128, 0, 128),
            'Pink': (255, 192, 203), 'Brown': (165, 42, 42), 'Gray': (128, 128, 128),
            'Black': (0, 0, 0), 'White': (255, 255, 255), 'Cyan': (0, 255, 255),
            'Magenta': (255, 0, 255), 'Navy': (0, 0, 128), 'Maroon': (128, 0, 0),
            'Olive': (128, 128, 0), 'Lime': (0, 255, 0), 'Aqua': (0, 255, 255),
            'Silver': (192, 192, 192), 'Teal': (0, 128, 128), 'Fuchsia': (255, 0, 255),
            'Gold': (255, 215, 0), 'Indigo': (75, 0, 130), 'Violet': (238, 130, 238),
            'Turquoise': (64, 224, 208), 'Coral': (255, 127, 80), 'Salmon': (250, 128, 114),
            'Khaki': (240, 230, 140), 'Crimson': (220, 20, 60)
        }
    
    def get_color_name(self, rgb_color):
        """Get color name using webcolors or fallback to custom mapping"""
        try:
            color_name = webcolors.rgb_to_name(rgb_color)
            return color_name.title()
        except ValueError:
            return self.get_closest_color_name(rgb_color)
    
    def get_closest_color_name(self, rgb_color):
        """Find closest color name using Euclidean distance"""
        r, g, b = rgb_color
        min_distance = float('inf')
        closest_color = 'Unknown'
        
        for color_name, (cr, cg, cb) in self.color_map.items():
            distance = ((r - cr) ** 2 + (g - cg) ** 2 + (b - cb) ** 2) ** 0.5
            if distance < min_distance:
                min_distance = distance
                closest_color = color_name
        
        return closest_color
    
    def rgb_to_hex(self, r, g, b):
        """Convert RGB to HEX"""
        return f"#{r:02x}{g:02x}{b:02x}".upper()
    
    def rgb_to_hsl(self, r, g, b):
        """Convert RGB to HSL"""
        hsl = colorsys.rgb_to_hls(r/255, g/255, b/255)
        h, s, l = int(hsl[0]*360), int(hsl[1]*100), int(hsl[2]*100)
        return h, s, l

def main():
    st.title("🎨 Color Detection Tool")
    st.markdown("### Analyze colors from uploaded images with advanced color information")
    
    # Initialize color detector
    detector = ColorDetector()
    
    # Sidebar
    st.sidebar.title("🎯 Controls")
    
    # Upload image
    uploaded_file = st.sidebar.file_uploader(
        "📁 Upload Image", 
        type=['jpg', 'jpeg', 'png', 'bmp', 'gif', 'tiff'],
        help="Upload an image to analyze colors"
    )
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("🖼️ Image Analysis")
        
        if uploaded_file is not None:
            # Load and display image
            image = Image.open(uploaded_file)
            
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Display image
            st.image(image, caption="Click on the image below to detect colors", use_column_width=True)
            
            # Convert PIL to OpenCV format
            cv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            
            # Create clickable areas using streamlit-click-detector alternative
            st.markdown("**Instructions:** Use the coordinate inputs below to specify a point on the image")
            
            # Coordinate input
            col_x, col_y = st.columns(2)
            with col_x:
                x_coord = st.number_input(
                    "X Coordinate", 
                    min_value=0, 
                    max_value=image.width-1, 
                    value=image.width//2,
                    help=f"X coordinate (0 to {image.width-1})"
                )
            with col_y:
                y_coord = st.number_input(
                    "Y Coordinate", 
                    min_value=0, 
                    max_value=image.height-1, 
                    value=image.height//2,
                    help=f"Y coordinate (0 to {image.height-1})"
                )
            
            # Detect color at specified coordinates
            if st.button("🎯 Detect Color at Coordinates", type="primary"):
                try:
                    # Get pixel color (OpenCV uses BGR, convert to RGB)
                    bgr_color = cv_image[y_coord, x_coord]
                    rgb_color = tuple(reversed(bgr_color))
                    r, g, b = rgb_color
                    
                    # Store in session state
                    st.session_state.current_color = rgb_color
                    st.session_state.current_coords = (x_coord, y_coord)
                    
                    st.success(f"Color detected at ({x_coord}, {y_coord})")
                    
                except Exception as e:
                    st.error(f"Error detecting color: {str(e)}")
            
            # Alternative: Color picker for manual selection
            st.markdown("---")
            st.markdown("**Alternative:** Use the color picker below")
            picked_color = st.color_picker("🎨 Pick a color manually", "#FF0000")
            
            if st.button("🎯 Analyze Picked Color"):
                # Convert hex to RGB
                hex_color = picked_color.lstrip('#')
                rgb_color = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
                st.session_state.current_color = rgb_color
                st.session_state.current_coords = "Manual Selection"
        
        else:
            st.info("👆 Please upload an image using the file uploader in the sidebar")
            
            # Show sample colors
            st.markdown("### 🌈 Sample Colors")
            sample_colors = ['#FF0000', '#00FF00', '#0000FF', '#FFFF00', '#FF00FF', '#00FFFF']
            cols = st.columns(len(sample_colors))
            
            for i, color in enumerate(sample_colors):
                with cols[i]:
                    if st.button(f"Test {color}", key=f"sample_{i}"):
                        hex_color = color.lstrip('#')
                        rgb_color = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
                        st.session_state.current_color = rgb_color
                        st.session_state.current_coords = f"Sample {color}"
    
    with col2:
        st.subheader("🎨 Color Information")
        
        # Display current color info
        if 'current_color' in st.session_state:
            r, g, b = st.session_state.current_color
            
            # Color preview
            color_hex = detector.rgb_to_hex(r, g, b)
            st.markdown(f"""
            <div style="width: 100%; height: 100px; background-color: {color_hex}; 
                        border: 2px solid #ccc; border-radius: 10px; margin: 10px 0;">
            </div>
            """, unsafe_allow_html=True)
            
            # Color information
            color_name = detector.get_color_name((r, g, b))
            h, s, l = detector.rgb_to_hsl(r, g, b)
            
            st.markdown(f"""
            **Color Name:** {color_name}  
            **RGB:** ({r}, {g}, {b})  
            **HEX:** {color_hex}  
            **HSL:** ({h}°, {s}%, {l}%)  
            **Position:** {st.session_state.current_coords}
            """)
            
            # Capture color button
            if st.button("💾 Capture This Color", type="secondary"):
                color_info = {
                    'name': color_name,
                    'rgb': (r, g, b),
                    'hex': color_hex,
                    'hsl': (h, s, l),
                    'position': st.session_state.current_coords
                }
                st.session_state.color_history.append(color_info)
                st.success(f"Captured {color_name}!")
        
        else:
            st.info("No color detected yet. Upload an image and detect a color!")
        
        # Color History
        st.markdown("---")
        st.subheader("📚 Color History")
        
        if st.session_state.color_history:
            # Clear history button
            if st.button("🗑️ Clear History", type="secondary"):
                st.session_state.color_history = []
                st.rerun()
            
            # Display history
            for i, color in enumerate(reversed(st.session_state.color_history[-10:]), 1):
                with st.expander(f"#{len(st.session_state.color_history)-i+1}: {color['name']}"):
                    col_preview, col_info = st.columns([1, 2])
                    
                    with col_preview:
                        st.markdown(f"""
                        <div style="width: 60px; height: 60px; background-color: {color['hex']}; 
                                    border: 1px solid #ccc; border-radius: 5px;">
                        </div>
                        """, unsafe_allow_html=True)
                    
                    with col_info:
                        st.markdown(f"""
                        **RGB:** {color['rgb']}  
                        **HEX:** {color['hex']}  
                        **HSL:** {color['hsl']}  
                        **Position:** {color['position']}
                        """)
        else:
            st.info("No colors captured yet. Detect and capture colors to build your palette!")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: gray; font-size: 14px;'>
        🎨 Color Detection Tool | Built with Streamlit & OpenCV | 
        <a href='https://github.com/shristishri' target='_blank'>GitHub</a>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()