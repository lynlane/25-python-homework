

"""
    目标：使模型等效于(x1 AND NOT x2) OR x3

    通过将每种取值下的式值画在以x1、x2、x3为三轴的立方体的八个角，容
    易看出此式的两种结果能被三维平面线性分开，且在取大于等于时参数可以取整，因此
    构造整数精度的单层线性神经网络即可实现等效逻辑。

    为了可以且快速找到全局最优解，采用sgd，本程序中可以3轮达到100%准确率。

"""



import numpy as np
import math
from functools import reduce
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D


# ---------------------- 训练 ----------------------
def gcd_multiple(numbers):
    return reduce(math.gcd, numbers)


# 打印训练目标与网络结构
print(f"训练目标：找到拟合 (x1 AND NOT x2) OR x3) 的表达式")
print(f"网络结构：x1*w1 + x2*w2 + x3*w3 + b >= 0 ， 损失函数\n")
print(f"====开始训练====\n")

# 训练数据
X = np.array([[0, 0, 0], [0, 0, 1], [0, 1, 0], [0, 1, 1], [1, 0, 0], [1, 0, 1], [1, 1, 0], [1, 1, 1]])
y = np.array([-1, 1, -1, 1, 1, 1, -1, 1])

# 初始化参数
np.random.seed(42)
weights = np.array([0, 0, 0])
bias = 0
initial_learning_rate = 2.0
min_learning_rate = 0.5
decay_rate = 0.9995
epochs = 100000
batch_size = 1
best_weights = weights.copy()
best_bias = bias
best_error = float('inf')

# 训练过程
for epoch in range(epochs):
    learning_rate = max(initial_learning_rate * (decay_rate ** epoch), min_learning_rate)
    linear_output = np.dot(X, weights) + bias
    predictions = np.where(linear_output >= 0, 1, -1)
    current_error = np.sum(np.abs(y - predictions))

    if current_error < best_error:
        best_error = current_error
        best_weights = weights.copy()
        best_bias = bias
        if best_error == 0:
            weights = best_weights
            bias = best_bias
            print(f"找到完美解，迭代次数: {epoch + 1}")
            break

    indices = np.random.permutation(len(X))
    for i in indices:
        x_i = X[i:i + batch_size]
        y_i = y[i:i + batch_size]
        linear_output_i = np.dot(x_i, weights) + bias
        prediction_i = 1 if linear_output_i >= 0 else -1
        error_i = y_i - prediction_i
        weight_update = learning_rate * np.dot(x_i.T, error_i)
        bias_update = learning_rate * np.mean(error_i)
        weights = np.round(weights + weight_update).astype(int)
        bias = round(bias + bias_update)

    if ((epoch + 1) % 100 == 0) | (epoch <= 10):
        print(f"迭代 {epoch + 1}/{epochs}，当前误差: {current_error}，最佳误差: {best_error}")

if best_error < current_error:
    weights = best_weights
    bias = best_bias
    print(f"使用最佳解，误差: {best_error}")


# ---------------------- 打印结果 ----------------------


print(f"\n模型参数: w = [{weights[0]}, {weights[1]}, {weights[2]}], b = {bias}")

# 化简表达式
coefficients = [weights[0], weights[1], weights[2], bias]
non_zero_coeffs = [abs(c) for c in coefficients if c != 0]
if non_zero_coeffs:
    gcd = gcd_multiple(non_zero_coeffs)
    if gcd > 1:
        weights = (weights // gcd).astype(int)
        bias = bias // gcd

print(f"化简得: w = [{weights[0]}, {weights[1]}, {weights[2]}], b = {bias}")




# 构造等效表达式
terms = []

# 处理x1的系数
if weights[0] != 0:
    coeff = weights[0]
    if coeff == 1:
        terms.append("x1")
    elif coeff == -1:
        terms.append("-x1")
    else:
        terms.append(f"{coeff}*x1")

# 处理x2的系数
if weights[1] != 0:
    coeff = weights[1]
    if coeff == 1:
        terms.append("x2")
    elif coeff == -1:
        terms.append("-x2")
    else:
        terms.append(f"{coeff}*x2")

# 处理x3的系数
if weights[2] != 0:
    coeff = weights[2]
    if coeff == 1:
        terms.append("x3")
    elif coeff == -1:
        terms.append("-x3")
    else:
        terms.append(f"{coeff}*x3")

# 处理偏置项
if bias != 0:
    terms.append(f"{bias}")

# 拼接所有项并处理符号
expr = " + ".join(terms).replace("+ -", "- ") + " ≥ 0"





# 验证结果（简化打印）
print(f"\n最终等效表达式: {expr}")
final_predictions = np.where(np.dot(X, weights) + bias >= 0, 1, -1)
print("此表达式下" + ("所有样本分类正确" if np.all(final_predictions == y) else "有样本分类错误"))


# ---------------------- 可视化 ----------------------
def plot_simple_3d(X, y, weights, bias):
    # 1. 创建3D图
    fig = plt.figure(figsize=(8, 6))
    ax = fig.add_subplot(111, projection='3d')

    # 2. 分离正负样本（红色=真，蓝色=假）
    pos = X[y == 1]  # 输出=1的样本
    neg = X[y == -1]  # 输出=0的样本

    # 3. 绘制顶点（简化样式：无边缘线、中等大小）
    ax.scatter(pos[:, 0], pos[:, 1], pos[:, 2], c='red', s=150, marker='o', label='True')
    ax.scatter(neg[:, 0], neg[:, 1], neg[:, 2], c='blue', s=150, marker='x', label='False')

    # 4. 绘制分类平面（简化：无文本标注，仅半透明平面）
    if weights[2] != 0:  # 确保x3系数非零，可解平面
        x1, x2 = np.meshgrid(np.linspace(-0.1, 1.1, 50), np.linspace(-0.1, 1.1, 50))
        x3 = -(weights[0] * x1 + weights[1] * x2 + bias) / weights[2]
        ax.plot_surface(x1, x2, x3, alpha=0.2, color='green', edgecolor='none')

    # 5. 简化坐标轴（仅标注x1/x2/x3，无额外刻度文本）
    ax.set_xlabel('x1', fontsize=12)
    ax.set_ylabel('x2', fontsize=12)
    ax.set_zlabel('x3', fontsize=12)
    ax.set_xlim(-0.1, 1.1)  # 仅保留必要范围，避免冗余
    ax.set_ylim(-0.1, 1.1)
    ax.set_zlim(-0.1, 1.1)
    ax.set_xticks([0, 1])  # 仅显示布尔值刻度（0/1）
    ax.set_yticks([0, 1])
    ax.set_zticks([0, 1])

    # 6. 极简图例（仅区分真假）
    ax.legend(loc='upper right', fontsize=10)

    plt.tight_layout()
    plt.show()


# 调用简化可视化函数
plot_simple_3d(X, y, weights, bias)