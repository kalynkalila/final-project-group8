# LINOVA — Interactive Linear Algebra Web Application

**Explore Mathematics. Visualize Possibilities.**

LINOVA is an interactive university Linear Algebra web application built with **Python**, **Streamlit**, **NumPy**, **Plotly**, **Matplotlib**, and **Pillow**.

---

## Features

### 1. Home Dashboard
- Clean purple & lavender light-mode SaaS dashboard
- Custom minimalist geometric LINOVA vector/matrix logo
- Direct navigation cards for **Vector Operations & Visualization** and **Geometric Transformations**
- **Meet Our Team** section (3 member cards with initials avatars or real photos)

### 2. Vector Operations & Visualization
All 8 core operations with exact NumPy calculations, LaTeX formulas, step-by-step derivations, edge-case handling (zero vectors, division by zero, dimension mismatch), and interactive **2D / 3D Plotly plots**:
1. Vector Addition (`A + B`)
2. Vector Subtraction (`A − B`)
3. Scalar Multiplication (`k · A`)
4. Dot Product (`A · B`)
5. Cross Product (`A × B`, 3D only with shaded spanned parallelogram)
6. Vector Magnitude (`||A||`)
7. Angle Between Two Vectors (`θ`, degrees & radians)
8. Vector Projection (`proj_B(A)`, scalar projection & orthogonal component)

### 3. Geometric Transformations
Interactive image transformation studio powered by **3×3 homogeneous coordinate matrices** and NumPy vectorized **inverse mapping with bilinear interpolation**:
1. **Rotation** (counter-clockwise around image center)
2. **Scaling** (`sx`, `sy`, with singular-matrix handling)
3. **Reflection** (X-axis, Y-axis, Origin)
4. **Shearing** (`shx`, `shy`)
5. **Translation** (`tx`, `ty` via homogeneous coordinates)

Supports **PNG / JPG uploads**, a built-in geometric sample graphic, live symbolic & numeric 3×3 matrix display, determinant & corner coordinate mapping, side-by-side centered Cartesian comparison, and **Download Transformed PNG**.

### 4. Meet Our Team
- Edit member names, student IDs, majors, batches, or photo filenames in [`data/team.py`](data/team.py).
- Drop real portrait photos into [`assets/team/`](assets/team/) to automatically replace initials avatars.

---

## Project Structure

```text
LINOVA WEB APP/
├── app.py                              # Entry point, sidebar navigation, page router
├── requirements.txt                    # Deployment dependencies
├── .streamlit/
│   └── config.toml                     # Light-mode brand theme & sidebar config
├── assets/
│   ├── linova_logo.svg                 # Minimalist geometric logo
│   └── team/                           # Optional real member portrait images
├── data/
│   └── team.py                         # Easy-to-edit team member records
├── pages/
│   ├── home.py                         # Landing dashboard
│   ├── vector_operations.py            # 8 vector operations + 2D/3D Plotly visuals
│   ├── geometric_transformations.py    # 5 matrix image transformations + upload
│   └── about_team.py                   # Meet Our Team page
├── utils/
│   ├── styles.py                       # Exact color palette, CSS, SVG icons
│   ├── vector_math.py                  # NumPy vector engine & Plotly figure builders
│   └── transformations.py              # Homogeneous 3×3 matrix engine & Pillow/NumPy warp
└── tests/
    └── test_linova_math.py             # Unit tests for all math & image operations
```

---

## Running Locally (VS Code / Terminal)

1. Open the project folder in **Visual Studio Code**.
2. Create and activate a virtual environment (recommended):
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```
3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
4. Launch LINOVA:
   ```powershell
   streamlit run app.py
   ```
5. Open the local URL printed in the terminal (usually `http://localhost:8501`).

### Running the Mathematical Verification Tests
```powershell
python -m unittest discover -s tests -v
```

---

## Deploying to Streamlit Community Cloud via GitHub

1. Initialize a Git repository and push this project to GitHub:
   ```powershell
   git init
   git add .
   git commit -m "Initial commit: LINOVA Linear Algebra Web App"
   git branch -M main
   git remote add origin https://github.com/<your-username>/<your-repo-name>.git
   git push -u origin main
   ```
2. Visit [share.streamlit.io](https://share.streamlit.io/) and sign in with GitHub.
3. Click **New app** and select:
   - **Repository:** `<your-username>/<your-repo-name>`
   - **Branch:** `main`
   - **Main file path:** `app.py`
4. Click **Deploy!** Streamlit Community Cloud automatically installs all packages from `requirements.txt` and applies `.streamlit/config.toml`.

---

## Brand Color Palette (Light Mode)
| Token | Hex |
| --- | --- |
| Primary Purple | `#6D5CE8` |
| Deep Purple | `#312E81` |
| Lavender | `#A78BFA` |
| Soft Lavender | `#EDE9FE` |
| Page Background | `#F8F7FC` |
| White | `#FFFFFF` |
| Main Text | `#27243A` |
| Secondary Text | `#858197` |

---

*LINOVA | Linear Algebra Final Project 2026*
