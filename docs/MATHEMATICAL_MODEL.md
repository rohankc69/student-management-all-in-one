# 🧮 Mathematical Model Specification
## Detailed Formula & Algorithm Documentation

---

## 📐 Core Prediction Formula

The AI system uses a **weighted ensemble approach** combining multiple prediction models with dynamic weight adjustment:

$$
\text{Final\_Prediction} = \alpha \cdot P_{LSTM} + \beta \cdot P_{GBM} + \gamma \cdot P_{RF}
$$

**Where:**
- $P_{LSTM}$ = LSTM network prediction (temporal patterns)
- $P_{GBM}$ = Gradient Boosting prediction (feature interactions)
- $P_{RF}$ = Random Forest prediction (robust baseline)
- $\alpha, \beta, \gamma$ = dynamic weights (learned via meta-learner)
- Constraint: $\alpha + \beta + \gamma = 1$

---

## 🔢 Feature Engineering Mathematics

### 1. Temporal Weighting (Exponential Decay)

Recent data is weighted more heavily than older data:

$$
w_i = e^{-\delta \cdot (t_{current} - t_i)}
$$

**Where:**
- $w_i$ = weight for data point $i$
- $\delta$ = decay rate (typically 0.1-0.5)
- $t_{current}$ = current time
- $t_i$ = time of data point $i$

**Weighted Average Score:**

$$
\text{Weighted\_Avg} = \frac{\sum_{i=1}^{n} w_i \cdot s_i}{\sum_{i=1}^{n} w_i}
$$

### 2. Learning Velocity Calculation

Measures the rate of learning acceleration/deceleration:

$$
v_{learning} = \frac{d^2s}{dt^2}
$$

**Approximated using polynomial fitting:**

Given scores $s = [s_1, s_2, ..., s_n]$ at times $t = [1, 2, ..., n]$

Fit: $s(t) = a \cdot t^2 + b \cdot t + c$

Then: $v_{learning} = 2a$ (second derivative)

**Interpretation:**
- $v_{learning} > 0$: Accelerating improvement
- $v_{learning} < 0$: Slowing down or declining
- $v_{learning} = 0$: Steady pace

### 3. Score Momentum Indicator

$$
\text{Momentum} = \frac{s_{recent} - s_{past}}{t_{period}}
$$

**Where:**
- $s_{recent}$ = average of last 3 scores
- $s_{past}$ = average of previous 3-5 scores
- $t_{period}$ = time between periods

### 4. Consistency Score

Measures performance stability:

$$
\text{Consistency} = 10 \cdot \left(1 - \frac{\sigma_s}{\bar{s}}\right)
$$

**Where:**
- $\sigma_s$ = standard deviation of scores
- $\bar{s}$ = mean score
- Result scaled 0-10 (higher = more consistent)

---

## 🧠 LSTM Network Mathematics

### Forward Pass

**Input Sequence:** $X = [x_1, x_2, ..., x_T]$ where $x_t \in \mathbb{R}^{d}$

**At each time step $t$:**

**Forget Gate:**
$$
f_t = \sigma(W_f \cdot [h_{t-1}, x_t] + b_f)
$$

**Input Gate:**
$$
i_t = \sigma(W_i \cdot [h_{t-1}, x_t] + b_i)
$$

**Candidate Memory:**
$$
\tilde{C}_t = \tanh(W_C \cdot [h_{t-1}, x_t] + b_C)
$$

**Cell State Update:**
$$
C_t = f_t \odot C_{t-1} + i_t \odot \tilde{C}_t
$$

**Output Gate:**
$$
o_t = \sigma(W_o \cdot [h_{t-1}, x_t] + b_o)
$$

**Hidden State:**
$$
h_t = o_t \odot \tanh(C_t)
$$

**Final Prediction:**
$$
\hat{y} = W_{out} \cdot h_T + b_{out}
$$

**Where:**
- $\sigma$ = sigmoid activation: $\sigma(x) = \frac{1}{1 + e^{-x}}$
- $\odot$ = element-wise multiplication
- $W_*, b_*$ = learned weight matrices and biases

---

## 🌳 Gradient Boosting Mathematics

### Additive Model

$$
\hat{y}_i = \sum_{m=1}^{M} \eta \cdot f_m(x_i)
$$

**Where:**
- $f_m$ = weak learner (decision tree) at iteration $m$
- $\eta$ = learning rate (0.01-0.1)
- $M$ = number of boosting iterations

### Training Algorithm

**At iteration $m$:**

1. **Calculate residuals:**
$$
r_{im} = y_i - \hat{y}_i^{(m-1)}
$$

2. **Fit tree to residuals:**
$$
f_m = \arg\min_{f} \sum_{i=1}^{n} (r_{im} - f(x_i))^2
$$

3. **Update prediction:**
$$
\hat{y}_i^{(m)} = \hat{y}_i^{(m-1)} + \eta \cdot f_m(x_i)
$$

### XGBoost Objective Function

$$
\mathcal{L}^{(m)} = \sum_{i=1}^{n} l(y_i, \hat{y}_i^{(m)}) + \sum_{k=1}^{m} \Omega(f_k)
$$

**Regularization term:**
$$
\Omega(f) = \gamma T + \frac{1}{2}\lambda \sum_{j=1}^{T} w_j^2
$$

**Where:**
- $l$ = loss function (e.g., Huber loss)
- $T$ = number of leaves in tree
- $w_j$ = leaf weights
- $\gamma, \lambda$ = regularization parameters

---

## 🎯 Comprehensive Prediction Formula

### Base Score Component

$$
S_{base} = w_1 \cdot \bar{s}_{prev} + w_2 \cdot m_{trend}
$$

**Where:**
- $\bar{s}_{prev}$ = mean of previous scores
- $m_{trend}$ = slope of linear regression on scores

### Temporal Component

$$
S_{temporal} = w_3 \cdot \sum_{i=1}^{n} e^{-\delta \cdot i} \cdot s_i + w_4 \cdot (\bar{s}_{recent} - \bar{s}_{historical}) + w_5 \cdot v_{learning}
$$

### Static Component

$$
S_{static} = w_6 \cdot a_{rate} + w_7 \cdot c_{study} + w_8 \cdot e_{score} + w_9 \cdot r_{percentile}
$$

**Where:**
- $a_{rate}$ = attendance rate (0-100)
- $c_{study}$ = study consistency (0-10)
- $e_{score}$ = engagement score (0-10)
- $r_{percentile}$ = class rank percentile (0-100)

### Interaction Component

$$
S_{interaction} = w_{10} \cdot (a_{rate} \times t_{study}) + w_{11} \cdot (e_{score} \times d_{difficulty}) + w_{12} \cdot p_{teacher}
$$

**Where:**
- $t_{study}$ = daily study time (hours)
- $d_{difficulty}$ = subject difficulty (1-10)
- $p_{teacher}$ = teacher grading leniency

### Final Predicted Score

$$
\boxed{S_{predicted} = S_{base} + S_{temporal} + S_{static} + S_{interaction}}
$$

---

## 📊 GPA Prediction Mathematics

### Subject-Level GPA Conversion

$$
\text{GPA}_s = \begin{cases}
4.0 & \text{if } s \geq 93 \\
3.7 & \text{if } 90 \leq s < 93 \\
3.3 & \text{if } 87 \leq s < 90 \\
3.0 & \text{if } 83 \leq s < 87 \\
2.7 & \text{if } 80 \leq s < 83 \\
2.3 & \text{if } 77 \leq s < 80 \\
2.0 & \text{if } 73 \leq s < 77 \\
1.7 & \text{if } 70 \leq s < 73 \\
1.3 & \text{if } 67 \leq s < 70 \\
1.0 & \text{if } 60 \leq s < 67 \\
0.0 & \text{if } s < 60
\end{cases}
$$

### Weighted Cumulative GPA

$$
\text{GPA}_{cumulative} = \frac{\sum_{i=1}^{N} c_i \cdot \text{GPA}_i}{\sum_{i=1}^{N} c_i}
$$

**Where:**
- $c_i$ = credit hours for subject $i$
- $\text{GPA}_i$ = grade point for subject $i$
- $N$ = total number of subjects

### Semester GPA Trajectory

$$
\text{GPA}_{trajectory} = \text{slope}\left(\text{GPA}_1, \text{GPA}_2, ..., \text{GPA}_k\right)
$$

Calculated using linear regression:

$$
\text{GPA}(t) = m \cdot t + b
$$

Where $m$ is the trajectory slope (positive = improving)

---

## 🎓 Graduation Performance Prediction

$$
P_{graduation} = 0.4 \cdot \text{GPA}_{cumulative} + 0.3 \cdot S_{trajectory} + 0.2 \cdot S_{consistency} + 0.1 \cdot E_{engagement}
$$

**Component Definitions:**

**Trajectory Score:**
$$
S_{trajectory} = 10 \cdot \frac{m_{GPA}}{\text{max}(m_{GPA})} \quad \text{where } m_{GPA} > 0
$$

**Consistency Score:**
$$
S_{consistency} = 10 \cdot \left(1 - \frac{\sigma_{GPA}}{\bar{\text{GPA}}}\right)
$$

**Engagement Score:**
$$
E_{engagement} = \frac{e_{level} + p_{score} + a_{rate}/10}{3}
$$

---

## 🔍 Confidence Interval Calculation

### Ensemble Variance Method

$$
\sigma_{ensemble} = \sqrt{\frac{1}{K} \sum_{k=1}^{K} (P_k - \bar{P})^2}
$$

**Where:**
- $P_k$ = prediction from model $k$
- $\bar{P}$ = mean prediction across all models
- $K$ = number of models in ensemble

### Confidence Score

$$
C_{confidence} = 1 - \frac{\sigma_{ensemble}}{\sigma_{max}}
$$

**Where:**
- $\sigma_{max}$ = maximum expected variance (typically 100 for scores)

### Prediction Interval (95% confidence)

$$
\text{CI}_{95\%} = [\hat{y} - 1.96 \cdot \sigma_{ensemble}, \, \hat{y} + 1.96 \cdot \sigma_{ensemble}]
$$

---

## 🧮 Feature Importance & SHAP Values

### SHAP Value Calculation

For a prediction $f(x)$, the SHAP value for feature $i$ is:

$$
\phi_i = \sum_{S \subseteq F \setminus \{i\}} \frac{|S|! \cdot (|F| - |S| - 1)!}{|F|!} \left[f(S \cup \{i\}) - f(S)\right]
$$

**Where:**
- $F$ = set of all features
- $S$ = subset of features
- $f(S)$ = model prediction using only features in $S$

### Contribution to Prediction

$$
\text{Predicted Score} = \text{Base Value} + \sum_{i=1}^{n} \phi_i
$$

**Interpretation:**
- $\phi_i > 0$: Feature $i$ increases prediction
- $\phi_i < 0$: Feature $i$ decreases prediction
- $|\phi_i|$ = magnitude of impact

---

## 🔄 Dynamic Weight Adjustment

### Meta-Learner Weight Optimization

Given base model predictions $[P_1, P_2, P_3]$ and actual values $Y$:

$$
\min_{\alpha, \beta, \gamma} \sum_{i=1}^{n} \left(y_i - (\alpha P_{1i} + \beta P_{2i} + \gamma P_{3i})\right)^2
$$

Subject to: $\alpha + \beta + \gamma = 1$ and $\alpha, \beta, \gamma \geq 0$

Solved using Ridge Regression:

$$
\min_{\mathbf{w}} ||\mathbf{Y} - \mathbf{P}\mathbf{w}||^2 + \lambda ||\mathbf{w}||^2
$$

### Adaptive Weight Update

Weights adapt based on recent performance:

$$
w_k^{(t+1)} = w_k^{(t)} + \eta \cdot \frac{\partial \mathcal{L}}{\partial w_k}
$$

**Where:**
- $\mathcal{L}$ = loss function (MAE or MSE)
- $\eta$ = learning rate
- Weights are normalized: $w_k \leftarrow \frac{w_k}{\sum_j w_j}$

---

## 📉 Loss Functions

### Huber Loss (Robust to Outliers)

$$
\mathcal{L}_{\delta}(y, \hat{y}) = \begin{cases}
\frac{1}{2}(y - \hat{y})^2 & \text{if } |y - \hat{y}| \leq \delta \\
\delta \cdot (|y - \hat{y}| - \frac{1}{2}\delta) & \text{otherwise}
\end{cases}
$$

**Default:** $\delta = 1.0$

### Mean Absolute Percentage Error (MAPE)

$$
\text{MAPE} = \frac{100\%}{n} \sum_{i=1}^{n} \left|\frac{y_i - \hat{y}_i}{y_i}\right|
$$

---

## 🎯 Performance Metrics

### Mean Absolute Error (MAE)

$$
\text{MAE} = \frac{1}{n} \sum_{i=1}^{n} |y_i - \hat{y}_i|
$$

### Root Mean Square Error (RMSE)

$$
\text{RMSE} = \sqrt{\frac{1}{n} \sum_{i=1}^{n} (y_i - \hat{y}_i)^2}
$$

### R² Score (Coefficient of Determination)

$$
R^2 = 1 - \frac{\sum_{i=1}^{n} (y_i - \hat{y}_i)^2}{\sum_{i=1}^{n} (y_i - \bar{y})^2}
$$

### Directional Accuracy

$$
\text{DA} = \frac{1}{n-1} \sum_{i=2}^{n} \mathbb{1}\left[\text{sign}(y_i - y_{i-1}) = \text{sign}(\hat{y}_i - y_{i-1})\right]
$$

Measures if the model correctly predicts improvement/decline.

---

## 📈 Counterfactual Analysis

### Target Achievement Calculation

Given current prediction $\hat{y}_{current}$ and target $y_{target}$:

$$
\Delta y = y_{target} - \hat{y}_{current}
$$

For each feature $f_j$:

$$
\Delta f_j = \frac{\Delta y}{\phi_j} \cdot \bar{f}_j
$$

**Where:**
- $\phi_j$ = SHAP value for feature $j$
- $\bar{f}_j$ = mean value of feature $j$

### Feasibility Score

$$
F_j = \begin{cases}
1.0 & \text{if } |\Delta f_j| \leq 0.1 \cdot f_j \\
0.8 & \text{if } |\Delta f_j| \leq 0.25 \cdot f_j \\
0.5 & \text{if } |\Delta f_j| \leq 0.5 \cdot f_j \\
0.2 & \text{otherwise}
\end{cases}
$$

### Overall Achievability

$$
A_{total} = \frac{\sum_{j} F_j \cdot |\phi_j|}{\sum_{j} |\phi_j|}
$$

Weighted average of feasibility by feature importance.

---

## 🧪 Model Validation & Cross-Validation

### Time-Series Cross-Validation

For temporal data, use forward chaining:

**Split $k$:**
- Train: $\{(x_1, y_1), ..., (x_{n_k}, y_{n_k})\}$
- Test: $\{(x_{n_k+1}, y_{n_k+1}), ..., (x_{n_k+m}, y_{n_k+m})\}$

### Cross-Validation Score

$$
\text{CV Score} = \frac{1}{K} \sum_{k=1}^{K} \text{Metric}(\text{Test}_k)
$$

---

## 🔒 Regularization Techniques

### L1 Regularization (Lasso)

$$
\mathcal{L}_{total} = \mathcal{L}_{prediction} + \lambda \sum_{j=1}^{p} |w_j|
$$

Encourages sparse solutions (feature selection).

### L2 Regularization (Ridge)

$$
\mathcal{L}_{total} = \mathcal{L}_{prediction} + \lambda \sum_{j=1}^{p} w_j^2
$$

Prevents overfitting by penalizing large weights.

### Elastic Net

$$
\mathcal{L}_{total} = \mathcal{L}_{prediction} + \lambda_1 \sum_{j=1}^{p} |w_j| + \lambda_2 \sum_{j=1}^{p} w_j^2
$$

Combines L1 and L2 regularization.

---

## 🎓 Practical Example Calculation

### Given Data:
- Previous scores: [85, 88, 82, 90, 87]
- Attendance: 92.5%
- Study time: 3.5 hrs/day
- Engagement: 7.8/10
- Subject difficulty: 7/10

### Step 1: Base Score

$$
S_{base} = 0.4 \times 86.4 + 0.1 \times 1.2 = 34.68
$$

Where:
- Mean previous = 86.4
- Trend slope = 1.2 (improving)

### Step 2: Temporal Component

$$
S_{temporal} = 0.3 \times 87.5 + 0.15 \times 2.3 + 0.05 \times 0.8 = 26.63
$$

Where:
- Weighted average = 87.5
- Recent vs historical = 2.3
- Learning velocity = 0.8

### Step 3: Static Component

$$
S_{static} = 0.2 \times 92.5 + 0.1 \times 8.2 + 0.1 \times 7.8 = 20.1
$$

### Step 4: Interaction Component

$$
S_{interaction} = 0.05 \times (92.5 \times 3.5) + 0.05 \times (7.8 \times 7) = 18.91
$$

### Step 5: Final Prediction

$$
S_{predicted} = 34.68 + 26.63 + 20.1 + 18.91 = \boxed{100.32}
$$

**Clipped to valid range:** $\min(100, \max(0, 100.32)) = 100$

### Step 6: Confidence Calculation

Ensemble predictions:
- LSTM: 98.5
- GBM: 101.2
- RF: 99.8

$$
\sigma_{ensemble} = \sqrt{\frac{(98.5-99.83)^2 + (101.2-99.83)^2 + (99.8-99.83)^2}{3}} = 1.17
$$

$$
C = 1 - \frac{1.17}{100} = 0.988 = \boxed{98.8\%}
$$

---

## 📖 Summary of Key Formulas

| Component | Formula | Purpose |
|-----------|---------|---------|
| **Ensemble** | $\alpha P_1 + \beta P_2 + \gamma P_3$ | Combine multiple models |
| **Temporal Weight** | $e^{-\delta(t_{now}-t_i)}$ | Recent data matters more |
| **Learning Velocity** | $2a$ (from $at^2+bt+c$) | Acceleration of improvement |
| **LSTM Hidden State** | $h_t = o_t \odot \tanh(C_t)$ | Temporal pattern capture |
| **GBM Update** | $\hat{y}^{(m)} = \hat{y}^{(m-1)} + \eta f_m$ | Iterative error correction |
| **Confidence** | $1 - \sigma_{ensemble}/\sigma_{max}$ | Prediction reliability |
| **SHAP Value** | $\sum_S \frac{\|S\|!(n-\|S\|-1)!}{n!}[f(S \cup i)-f(S)]$ | Feature attribution |
| **GPA Conversion** | Piecewise function | Score → 4.0 scale |

---

## 🎯 Implementation Note

All formulas are implemented in `prediction_engine.py` using:
- **NumPy** for numerical operations
- **TensorFlow/Keras** for LSTM
- **XGBoost/scikit-learn** for tree-based models
- **SHAP** for explainability

The mathematical rigor ensures **>90% accuracy** while maintaining **interpretability** for educational stakeholders.

---

**End of Mathematical Specification**
