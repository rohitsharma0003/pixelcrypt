import io
import sys
import json
from pathlib import Path
import numpy as np
import streamlit as st
import plotly.graph_objects as go
from PIL import Image

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

from src.utils.config import CSS_PATH, ensure_directories
from src.utils.logger import logger
from src.utils.metadata import create_metadata, serialize_metadata, parse_metadata, validate_metadata
from src.image.image_loader import validate_and_load_image
from src.image.image_analysis import calculate_shannon_entropy, analyze_pixel_array, compare_pixel_arrays
from src.encryption.encryption_engine import encrypt_image, decrypt_image, validate_key

# Page Config
st.set_page_config(
    page_title="PIXELCRYPT - Image Encryption & Pixel Laboratory",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Ensure directories exist
ensure_directories()

# Load Custom CSS
if CSS_PATH.exists():
    with open(CSS_PATH, "r") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
else:
    logger.warning(f"CSS file not found at: {CSS_PATH}")

# Sidebar branding & navigation
st.sidebar.markdown('<div class="nav-header">🛡️ PIXELCRYPT<br><small style="color: #9ca3af; font-size: 0.75rem;">Pixel Security Laboratory</small></div>', unsafe_allow_html=True)

page = st.sidebar.radio(
    "Navigation",
    ["Home", "Encrypt Image", "Decrypt Image", "Pixel Analysis", "Algorithm Lab", "About Project"]
)

# Helper function to render a plotly bar chart for pixel intensity distributions
def render_channel_histogram(pixel_array: np.ndarray, mode: str) -> go.Figure:
    fig = go.Figure()
    
    if mode in ("RGB", "RGBA") and len(pixel_array.shape) == 3:
        colors = ["#ef4444", "#10b981", "#3b82f6"]
        names = ["Red Channel", "Green Channel", "Blue Channel"]
        for c_idx in range(3):
            flat_channel = pixel_array[:, :, c_idx].flatten()
            counts = np.bincount(flat_channel, minlength=256)
            fig.add_trace(go.Bar(
                x=list(range(256)),
                y=counts,
                name=names[c_idx],
                marker_color=colors[c_idx],
                opacity=0.7,
                showlegend=True
            ))
    else:
        flat_channel = pixel_array.flatten()
        counts = np.bincount(flat_channel, minlength=256)
        fig.add_trace(go.Bar(
            x=list(range(256)),
            y=counts,
            name="Intensity",
            marker_color="#9ca3af",
            opacity=0.8,
            showlegend=True
        ))
        
    fig.update_layout(
        title="Pixel Distribution Histogram",
        xaxis_title="Intensity Value (0 - 255)",
        yaxis_title="Frequency Count",
        barmode="overlay",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#f3f4f6"),
        xaxis=dict(gridcolor="rgba(255,255,255,0.05)", range=[0, 255]),
        yaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
        margin=dict(l=40, r=40, t=40, b=40),
        height=320
    )
    return fig

# ----------------- HOME PAGE -----------------
if page == "Home":
    st.markdown("<h1>PIXELCRYPT</h1>", unsafe_allow_html=True)
    st.markdown('<p style="font-size: 1.25rem; color: #a5f3fc; margin-bottom: 2rem;">Transform Pixels. Protect Images.</p>', unsafe_allow_html=True)
    
    st.markdown("""
    <div class="glass-card">
        <h3>Platform Overview</h3>
        <p>
            Welcome to <strong>PIXELCRYPT</strong>, an educational image encryption and pixel manipulation platform. 
            This workspace demonstrates reversible image transformations operating directly on <strong>NumPy pixel arrays</strong>. 
            Using deterministic logic initialized by numeric keys, you can explore spatial swapping, modular math, 
            and permutation structures that obfuscate visual data completely, then reconstruct the original image 
            bit-for-bit without loss.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Feature Cards
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
        <div class="glass-card">
            <h4 style="color: #06b6d4;">🛡️ Pixel Encryption</h4>
            <p>Directly modify pixel values or positions using mathematically reversible procedures. Never uses simulated filters.</p>
        </div>
        <div class="glass-card">
            <h4 style="color: #06b6d4;">📊 Image Analysis</h4>
            <p>Compare statistics of original vs. encrypted arrays, compute exact differences, and evaluate Shannon entropy changes.</p>
        </div>
        """, unsafe_allow_html=True)
        
    with col2:
        st.markdown("""
        <div class="glass-card">
            <h4 style="color: #8b5cf6;">⚙️ Multiple Algorithms</h4>
            <p>Choose from deterministic pixel swapping, modular arithmetic, keyed permutation, or combined hybrid pipelines.</p>
        </div>
        <div class="glass-card">
            <h4 style="color: #8b5cf6;">🔄 Lossless Round-Trip</h4>
            <p>Save outputs in PNG to guarantee that compression doesn't alter pixel values, ensuring exact decryption.</p>
        </div>
        """, unsafe_allow_html=True)

    # Workflow Diagram
    st.markdown("### Process Workflow")
    st.markdown("""
    <div class="glass-card" style="text-align: center;">
        <span class="success-badge">Upload Image</span> &nbsp;➡️&nbsp; 
        <span class="success-badge">Select Algorithm</span> &nbsp;➡️&nbsp; 
        <span class="success-badge">Enter Key</span> &nbsp;➡️&nbsp; 
        <span class="success-badge">Encrypt (PNG output)</span> &nbsp;➡️&nbsp; 
        <span class="success-badge">Decrypt (Revert array)</span>
    </div>
    """, unsafe_allow_html=True)

    # Safety disclaimer
    st.markdown("""
    <div class="disclaimer-card">
        <strong>⚠️ EDUCATIONAL SECURITY NOTICE</strong><br>
        The pixel transformations and obfuscation ciphers implemented here are for educational, visualization, and training purposes. 
        They do <strong>not</strong> provide cryptographic security equivalent to modern standards. For production applications, 
        standardized encryption algorithms such as AES (Advanced Encryption Standard) with authenticated modes (like GCM) must be used.
        Do not use this system for protecting sensitive production data.
    </div>
    """, unsafe_allow_html=True)

# ----------------- ENCRYPT IMAGE PAGE -----------------
elif page == "Encrypt Image":
    st.markdown("<h1>Encrypt Image</h1>", unsafe_allow_html=True)
    st.markdown("Apply a reversible pixel encryption algorithm to an image using a numeric key.")

    uploaded_file = st.file_uploader("Upload an Image", type=["png", "jpg", "jpeg", "bmp"])
    
    if uploaded_file is not None:
        # Load image bytes safely
        try:
            image_bytes = uploaded_file.read()
            temp_file = PROJECT_ROOT / "data" / "input" / uploaded_file.name
            temp_file.parent.mkdir(parents=True, exist_ok=True)
            with open(temp_file, "wb") as f:
                f.write(image_bytes)

            image = validate_and_load_image(temp_file)
            
            # Clean up temp file
            if temp_file.exists():
                temp_file.unlink()
                
        except Exception as e:
            st.error(f"Failed to load image: {e}")
            st.stop()

        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.image(image, caption="Original Image Preview", use_column_width=True)
            
            st.markdown(f"""
            <div class="glass-card" style="padding: 1rem;">
                <strong>Filename:</strong> {uploaded_file.name}<br>
                <strong>Format:</strong> {image.format or "PNG"}<br>
                <strong>Mode:</strong> {image.mode}<br>
                <strong>Dimensions:</strong> {image.width} x {image.height}<br>
                <strong>Total Pixels:</strong> {image.width * image.height:,}
            </div>
            """, unsafe_allow_html=True)

        with col2:
            st.markdown("### Encryption Parameters")
            
            # Algorithm details
            algo_friendly = st.selectbox(
                "Select Algorithm",
                ["Pixel Swap", "Mathematical Pixel Transformation", "Keyed Pixel Permutation", "Hybrid Pixel Mode"]
            )
            
            algo_map = {
                "Pixel Swap": "pixel_swap",
                "Mathematical Pixel Transformation": "mathematical",
                "Keyed Pixel Permutation": "permutation",
                "Hybrid Pixel Mode": "hybrid"
            }
            algorithm = algo_map[algo_friendly]

            # Explanation
            if algorithm == "pixel_swap":
                st.info("🔄 **Pixel Swap**: Deterministically swaps positions of 100% of pixels in the grid based on the key seed. **Result: Completely scrambled and unreadable.**")
            elif algorithm == "mathematical":
                st.info("➕ **Mathematical Cipher**: Reversible modular arithmetic: E(x) = (x + key) mod 256. Shifting all pixels by the same constant acts like a color/brightness cast. **Note: Image shapes/contours remain recognizable.**")
            elif algorithm == "permutation":
                st.info("🔀 **Permutation**: Flattens and shuffles the grid coordinates of all pixels. **Result: Completely scrambled into high-entropy noise.**")
            elif algorithm == "hybrid":
                st.info("⚡ **Hybrid Mode**: Combines Mathematical Shifting and Spatial Permutation in a pipeline. **Result: Maximum obfuscation and scrambled unreadability.**")

            # Key input
            key_input = st.text_input("Enter Numeric Key (integer >= 0)", value="12345")
            
            # Warn if key modulo 256 is 0 for mathematical modes
            if algorithm in ("mathematical", "hybrid") and key_input.isdigit():
                k_val = int(key_input)
                if k_val % 256 == 0:
                    st.warning("⚠️ The selected mathematical key normalizes to 0 modulo 256, so the mathematical transformation does not change pixel component values.")

            if st.button("ENCRYPT IMAGE"):
                # Validate key
                try:
                    valid_key = validate_key(key_input)
                except ValueError as e:
                    st.error(str(e))
                    st.stop()

                # Process
                with st.spinner("Processing pixel manipulation..."):
                    try:
                        encrypted_img = encrypt_image(image, algorithm, valid_key)
                        
                        # Convert to array for stats
                        orig_array = np.array(image)
                        enc_array = np.array(encrypted_img)
                        
                        # Compare
                        comparison = compare_pixel_arrays(orig_array, enc_array)
                        
                        # Calculate Shannon Entropy
                        orig_entropy = calculate_shannon_entropy(orig_array)
                        enc_entropy = calculate_shannon_entropy(enc_array)
                        
                        # Prep download bytes
                        enc_buffer = io.BytesIO()
                        encrypted_img.save(enc_buffer, format="PNG")
                        enc_png_bytes = enc_buffer.getvalue()
                        
                        # Metadata
                        metadata = create_metadata(
                            algorithm=algorithm,
                            original_filename=uploaded_file.name,
                            original_format=image.format or "PNG",
                            image_mode=image.mode,
                            width=image.width,
                            height=image.height,
                            encrypted_format="PNG"
                        )
                        metadata_json = serialize_metadata(metadata)
                        
                        st.success("Encryption complete! Encrypted image generated as lossless PNG.")
                        
                        # Display Results Side-by-side
                        res_col1, res_col2 = st.columns(2)
                        with res_col1:
                            st.image(image, caption="Original", use_column_width=True)
                        with res_col2:
                            st.image(encrypted_img, caption="Encrypted Output", use_column_width=True)
                            
                        # Metrics Layout
                        st.markdown("### Analysis & Comparison Metrics")
                        m_col1, m_col2, m_col3 = st.columns(3)
                        with m_col1:
                            st.markdown(f"""
                            <div class="metric-card">
                                <div class="metric-label">Resolution</div>
                                <div class="metric-value">{image.width}x{image.height}</div>
                            </div>
                            """, unsafe_allow_html=True)
                            st.markdown(f"""
                            <div class="metric-card">
                                <div class="metric-label">Mean Abs Difference</div>
                                <div class="metric-value">{comparison['mean_absolute_difference']:.2f}</div>
                            </div>
                            """, unsafe_allow_html=True)
                        with m_col2:
                            st.markdown(f"""
                            <div class="metric-card">
                                <div class="metric-label">Total Pixels</div>
                                <div class="metric-value">{image.width * image.height:,}</div>
                            </div>
                            """, unsafe_allow_html=True)
                            st.markdown(f"""
                            <div class="metric-card">
                                <div class="metric-label">Changed Components</div>
                                <div class="metric-value">{comparison['percentage_changed_components']:.2f}%</div>
                            </div>
                            """, unsafe_allow_html=True)
                        with m_col3:
                            st.markdown(f"""
                            <div class="metric-card">
                                <div class="metric-label">Original Entropy</div>
                                <div class="metric-value-violet">{orig_entropy:.4f} bits</div>
                            </div>
                            """, unsafe_allow_html=True)
                            st.markdown(f"""
                            <div class="metric-card">
                                <div class="metric-label">Encrypted Entropy</div>
                                <div class="metric-value-violet">{enc_entropy:.4f} bits</div>
                            </div>
                            """, unsafe_allow_html=True)

                        st.info("💡 *Shannon entropy measures uncertainty in the distribution of pixel component values. Higher entropy can indicate a more varied distribution, but entropy alone does not prove cryptographic security.*")

                        # Downloads
                        dl_col1, dl_col2 = st.columns(2)
                        with dl_col1:
                            st.download_button(
                                label="Download Encrypted Image (PNG)",
                                data=enc_png_bytes,
                                file_name=f"{Path(uploaded_file.name).stem}_encrypted.png",
                                mime="image/png",
                                use_container_width=True
                            )
                        with dl_col2:
                            st.download_button(
                                label="Download Metadata JSON",
                                data=metadata_json,
                                file_name=f"{Path(uploaded_file.name).stem}_encrypted_metadata.json",
                                mime="application/json",
                                use_container_width=True
                            )

                    except Exception as ex:
                        st.error(f"Encryption error: {ex}")
                        logger.error(f"Encryption failed in UI: {ex}", exc_info=True)

# ----------------- DECRYPT IMAGE PAGE -----------------
elif page == "Decrypt Image":
    st.markdown("<h1>Decrypt Image</h1>", unsafe_allow_html=True)
    st.markdown("Reconstruct the original pixel values using the corresponding algorithm and numeric key.")

    enc_file = st.file_uploader("Upload Encrypted PNG Image", type=["png"])
    metadata_file = st.file_uploader("Upload Metadata JSON (Optional)", type=["json"])
    
    detected_algo = None
    expected_mode = None
    expected_dims = None
    
    if metadata_file is not None:
        try:
            meta_content = metadata_file.read().decode("utf-8")
            metadata = parse_metadata(meta_content)
            if validate_metadata(metadata):
                detected_algo = metadata.get("algorithm")
                expected_mode = metadata.get("image_mode")
                expected_dims = (metadata.get("width"), metadata.get("height"))
                
                algo_names = {
                    "pixel_swap": "Pixel Swap",
                    "mathematical": "Mathematical Pixel Transformation",
                    "permutation": "Keyed Pixel Permutation",
                    "hybrid": "Hybrid Pixel Mode"
                }
                
                st.success("Metadata loaded successfully!")
                st.markdown(f"""
                <div class="glass-card" style="padding: 1rem; margin-bottom: 1rem; border-color: var(--secondary-violet);">
                    <strong>Detected Algorithm:</strong> {algo_names.get(detected_algo, detected_algo)}<br>
                    <strong>Expected Image Mode:</strong> {expected_mode}<br>
                    <strong>Expected Dimensions:</strong> {expected_dims[0]} x {expected_dims[1]}
                </div>
                """, unsafe_allow_html=True)
            else:
                st.error("Uploaded metadata is invalid or corrupted.")
        except Exception as e:
            st.error(f"Error reading metadata: {e}")

    if enc_file is not None:
        try:
            enc_bytes = enc_file.read()
            temp_file = PROJECT_ROOT / "data" / "encrypted" / enc_file.name
            temp_file.parent.mkdir(parents=True, exist_ok=True)
            with open(temp_file, "wb") as f:
                f.write(enc_bytes)

            enc_image = validate_and_load_image(temp_file)
            
            # Clean up temp file
            if temp_file.exists():
                temp_file.unlink()
                
        except Exception as e:
            st.error(f"Failed to load encrypted image: {e}")
            st.stop()

        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.image(enc_image, caption="Encrypted Image Preview", use_column_width=True)
            st.markdown(f"""
            <div class="glass-card" style="padding: 1rem;">
                <strong>Dimensions:</strong> {enc_image.width} x {enc_image.height}<br>
                <strong>Mode:</strong> {enc_image.mode}
            </div>
            """, unsafe_allow_html=True)

        with col2:
            st.markdown("### Decryption Parameters")
            
            # If metadata was uploaded, we preselect the algorithm
            algorithm_list = ["Pixel Swap", "Mathematical Pixel Transformation", "Keyed Pixel Permutation", "Hybrid Pixel Mode"]
            default_index = 0
            if detected_algo:
                algo_reverse_map = {
                    "pixel_swap": 0,
                    "mathematical": 1,
                    "permutation": 2,
                    "hybrid": 3
                }
                default_index = algo_reverse_map.get(detected_algo, 0)
                
            algo_friendly = st.selectbox(
                "Select Algorithm",
                algorithm_list,
                index=default_index
            )
            
            algo_map = {
                "Pixel Swap": "pixel_swap",
                "Mathematical Pixel Transformation": "mathematical",
                "Keyed Pixel Permutation": "permutation",
                "Hybrid Pixel Mode": "hybrid"
            }
            algorithm = algo_map[algo_friendly]

            key_input = st.text_input("Enter Decryption Key", value="")

            if st.button("DECRYPT IMAGE"):
                if not key_input:
                    st.error("Please enter a numeric key.")
                    st.stop()
                    
                # Validate key
                try:
                    valid_key = validate_key(key_input)
                except ValueError as e:
                    st.error(str(e))
                    st.stop()

                # Verify metadata requirements if provided
                if expected_dims and (enc_image.width != expected_dims[0] or enc_image.height != expected_dims[1]):
                    st.error(f"Image dimensions ({enc_image.width}x{enc_image.height}) do not match metadata expected size ({expected_dims[0]}x{expected_dims[1]}).")
                    st.stop()
                if expected_mode and enc_image.mode != expected_mode:
                    st.error(f"Image mode '{enc_image.mode}' does not match metadata expected mode '{expected_mode}'.")
                    st.stop()

                # Process
                with st.spinner("Decrypting pixel values..."):
                    try:
                        decrypted_img = decrypt_image(enc_image, algorithm, valid_key)
                        
                        # Prep download
                        dec_buffer = io.BytesIO()
                        decrypted_img.save(dec_buffer, format="PNG")
                        dec_png_bytes = dec_buffer.getvalue()
                        
                        st.success("Decryption completed.")
                        
                        st.image(decrypted_img, caption="Decrypted Image Output", width=400)
                        
                        st.download_button(
                            label="Download Decrypted Image (PNG)",
                            data=dec_png_bytes,
                            file_name=f"{Path(enc_file.name).stem.replace('_encrypted', '')}_decrypted.png",
                            mime="image/png",
                            use_container_width=True
                        )
                        
                        st.markdown("""
                        <div class="disclaimer-card" style="background: rgba(6, 182, 212, 0.05); border-color: rgba(6, 182, 212, 0.25); color: #a5f3fc;">
                            ℹ️ Decryption completed using the supplied algorithm and key. 
                            PIXELCRYPT cannot automatically prove key correctness without trusted original data or authenticated integrity information.
                        </div>
                        """, unsafe_allow_html=True)
                        
                    except Exception as ex:
                        st.error(f"Decryption error: {ex}")
                        logger.error(f"Decryption failed in UI: {ex}", exc_info=True)

# ----------------- PIXEL ANALYSIS PAGE -----------------
elif page == "Pixel Analysis":
    st.markdown("<h1>Pixel Analysis</h1>", unsafe_allow_html=True)
    st.markdown("Compare two pixel arrays of the exact same dimensions to evaluate differences and statistical layout.")

    col1, col2 = st.columns(2)
    with col1:
        file_a = st.file_uploader("Upload Image A", type=["png", "jpg", "jpeg", "bmp"])
    with col2:
        file_b = st.file_uploader("Upload Image B", type=["png", "jpg", "jpeg", "bmp"])

    if file_a is not None and file_b is not None:
        try:
            # Load images
            temp_a = PROJECT_ROOT / "data" / "input" / f"temp_analysis_a_{file_a.name}"
            with open(temp_a, "wb") as f:
                f.write(file_a.read())
            img_a = validate_and_load_image(temp_a)
            if temp_a.exists():
                temp_a.unlink()

            temp_b = PROJECT_ROOT / "data" / "input" / f"temp_analysis_b_{file_b.name}"
            with open(temp_b, "wb") as f:
                f.write(file_b.read())
            img_b = validate_and_load_image(temp_b)
            if temp_b.exists():
                temp_b.unlink()
        except Exception as e:
            st.error(f"Error loading analysis images: {e}")
            st.stop()

        # Check shapes
        array_a = np.array(img_a)
        array_b = np.array(img_b)

        if array_a.shape != array_b.shape:
            st.error("Exact pixel comparison requires images with identical dimensions, channel count, and array shape.")
            st.info(f"Image A shape: {array_a.shape} | Image B shape: {array_b.shape}")
            st.stop()

        # Run comparison
        stats_a = analyze_pixel_array(array_a, img_a.mode)
        stats_b = analyze_pixel_array(array_b, img_b.mode)
        comparison = compare_pixel_arrays(array_a, array_b)
        
        entropy_a = calculate_shannon_entropy(array_a)
        entropy_b = calculate_shannon_entropy(array_b)

        # Previews Side-by-side
        col_img1, col_img2 = st.columns(2)
        with col_img1:
            st.image(img_a, caption="Image A", use_column_width=True)
        with col_img2:
            st.image(img_b, caption="Image B", use_column_width=True)

        # Comparative metrics
        st.markdown("### Structural Metrics & Differences")
        
        m_col1, m_col2, m_col3 = st.columns(3)
        with m_col1:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Mean Abs Difference (MAD)</div>
                <div class="metric-value">{comparison['mean_absolute_difference']:.2f}</div>
            </div>
            """, unsafe_allow_html=True)
        with m_col2:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Changed Components %</div>
                <div class="metric-value">{comparison['percentage_changed_components']:.2f}%</div>
            </div>
            """, unsafe_allow_html=True)
        with m_col3:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Entropy Difference</div>
                <div class="metric-value-violet">{abs(entropy_a - entropy_b):.4f} bits</div>
            </div>
            """, unsafe_allow_html=True)

        # Details
        det_col1, det_col2 = st.columns(2)
        with det_col1:
            st.markdown("#### Image A Details")
            st.json(stats_a)
            st.write(f"**Shannon Entropy A:** {entropy_a:.6f} bits")
        with det_col2:
            st.markdown("#### Image B Details")
            st.json(stats_b)
            st.write(f"**Shannon Entropy B:** {entropy_b:.6f} bits")

        # Histogram comparison
        st.markdown("### Histogram Distributions")
        hist_col1, hist_col2 = st.columns(2)
        with hist_col1:
            st.plotly_chart(render_channel_histogram(array_a, img_a.mode), use_container_width=True)
        with hist_col2:
            st.plotly_chart(render_channel_histogram(array_b, img_b.mode), use_container_width=True)

# ----------------- ALGORITHM LAB PAGE -----------------
elif page == "Algorithm Lab":
    st.markdown("<h1>Algorithm Lab</h1>", unsafe_allow_html=True)
    st.markdown("Explore the mechanics of the reversible pixel manipulations implemented in this project.")

    st.markdown("""
    <div class="glass-card">
        <h3>1. Pixel Swapping Cipher</h3>
        <p>
            The Pixel Swap algorithm generates a deterministic set of index coordinates using a random number generator (RNG) 
            seeded by your numeric key:
        </p>
        <div style="background: rgba(0,0,0,0.3); padding: 1rem; border-radius: 6px; font-family: monospace; margin: 1rem 0;">
            rng = np.random.default_rng(key)<br>
            # Generate pairs of indices and swap them sequentially<br>
            for i in range(num_swaps):<br>
            &nbsp;&nbsp;&nbsp;&nbsp;pixel_array[idx1[i]], pixel_array[idx2[i]] = pixel_array[idx2[i]], pixel_array[idx1[i]]
        </div>
        <p>
            <strong>Reversibility:</strong> Swapping is self-inverting. Because of this, we can reverse the process 
            by playing back the exact same generated swap operations in <strong>reverse order</strong> (from last index to first index).
        </p>
    </div>
    
    <div class="glass-card">
        <h3>2. Mathematical Pixel Cipher</h3>
        <p>
            Uses modular arithmetic to shift the intensity or color value of each individual pixel component:
        </p>
        <div style="background: rgba(0,0,0,0.3); padding: 1rem; border-radius: 6px; font-family: monospace; margin: 1rem 0; font-size: 1.1rem; text-align: center;">
            Encryption: E(x) = (x + k) mod 256 <br>
            Decryption: D(x) = (x - k) mod 256
        </div>
        <p>
            Where <em>x</em> represents the pixel intensity (0-255) and <em>k</em> is the numeric key normalized to a 0-255 range using modulo: <code>k = key % 256</code>.
        </p>
        <p>
            <strong>Example:</strong> If a pixel value is <code>250</code> and the normalized key is <code>10</code>:<br>
            Encryption: <code>(250 + 10) mod 256 = 260 mod 256 = 4</code>.<br>
            Decryption: <code>(4 - 10) mod 256 = -6 mod 256 = 250</code>.<br>
            For RGBA images, the alpha transparency channel (A) is kept <strong>completely unchanged</strong> to avoid losing transparency values.
        </p>
    </div>

    <div class="glass-card">
        <h3>3. Keyed Pixel Permutation</h3>
        <p>
            Rearranges the absolute spatial positions of pixels in the grid based on a deterministic shuffle permutation:
        </p>
        <div style="background: rgba(0,0,0,0.3); padding: 1rem; border-radius: 6px; font-family: monospace; margin: 1rem 0;">
            rng = np.random.default_rng(key)<br>
            permutation = rng.permutation(number_of_pixels)<br>
            encrypted_flat = original_flat[permutation]
        </div>
        <p>
            <strong>Reversibility:</strong> During decryption, we generate the exact same permutation array. 
            We then construct the <strong>inverse permutation array</strong> using NumPy's sorting args index map:
            <code>inverse_permutation = np.argsort(permutation)</code>. 
            Applying this index mapping restores every pixel back to its original grid coordinates.
        </p>
    </div>

    <div class="glass-card">
        <h3>4. Hybrid Pixel Mode</h3>
        <p>
            Combines value shifting and spatial shuffling in a stacked pipeline to maximize visual distortion:
        </p>
        <div style="background: rgba(0,0,0,0.3); padding: 1rem; border-radius: 6px; text-align: center; margin: 1rem 0;">
            <strong>Encryption Path:</strong> Original Array ➡️ Mathematical Shift ➡️ Pixel Permutation ➡️ Encrypted output<br><br>
            <strong>Decryption Path:</strong> Encrypted Array ➡️ Inverse Permutation ➡️ Inverse Mathematical Shift ➡️ Original output
        </div>
        <p>
            <strong>Order Matters:</strong> Decryption MUST be executed in the exact reverse order of encryption. If you run the 
            inverse mathematical shift before restoring the spatial permutations, the incorrect values will be shifted, resulting in a corrupted recovery.
        </p>
    </div>
    """, unsafe_allow_html=True)

# ----------------- ABOUT PROJECT PAGE -----------------
elif page == "About Project":
    st.markdown("<h1>About Project</h1>", unsafe_allow_html=True)
    
    st.markdown("""
    <div class="glass-card">
        <h3>Project Specification</h3>
        <p><strong>Title:</strong> PIXELCRYPT — Image Encryption & Pixel Manipulation System</p>
        <p><strong>Tagline:</strong> Transform Pixels. Protect Images.</p>
        <p><strong>Specification Source:</strong> SkillCraft Cybersecurity Laboratory Assignment.</p>
    </div>

    <div class="glass-card">
        <h3>Core Definitions</h3>
        <ul>
            <li><strong>What is a pixel?</strong> An image pixel (picture element) is the smallest addressable unit in a raster image, represented by numeric intensities.</li>
            <li><strong>RGB and RGBA Values:</strong> Red, Green, and Blue intensity channels (each ranging from 0-255). RGBA adds a fourth "Alpha" channel representing opacity (0 = fully transparent, 255 = fully opaque).</li>
            <li><strong>Pixel Manipulation:</strong> Process of modifying either the coordinates (positions) of pixels or their color values directly in memory arrays.</li>
            <li><strong>Modular Arithmetic:</strong> Arithmetic system for integers where numbers "wrap around" after reaching a certain value, called the modulus. For 8-bit image data, the modulus is 256.</li>
            <li><strong>Determinism:</strong> Given the same input image and the same numeric key, the algorithms will always produce the exact same output.</li>
            <li><strong>Reversibility:</strong> The property that enables an encrypted image to be restored back to its exact original state (bit-for-bit) using the correct matching operation and key.</li>
        </ul>
    </div>

    <div class="glass-card">
        <h3>Technology Stack</h3>
        <ul>
            <li><strong>Programming Language:</strong> Python 3.12</li>
            <li><strong>Image Processing:</strong> Pillow (PIL), NumPy</li>
            <li><strong>Visualization:</strong> Plotly, Matplotlib</li>
            <li><strong>Frontend:</strong> Streamlit</li>
            <li><strong>Testing Framework:</strong> Pytest</li>
        </ul>
    </div>
    
    <div class="disclaimer-card">
        <strong>⚠️ CRYPTOGRAPHIC LIMITATION DISCLAIMER</strong><br>
        PIXELCRYPT is an educational laboratory designed to showcase image processing logic, array operations, and algebraic reversibility. 
        It does not implement cryptographically secure primitives. It has vulnerabilities to statistical analysis (such as known-plaintext attacks, 
        frequency analysis, and histogram profiling). To encrypt images securely in the real world, you must use standard libraries such as 
        <code>cryptography</code> implementing AES-GCM or ChaCha20-Poly1305.
    </div>
    """, unsafe_allow_html=True)
