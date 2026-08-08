import os
import pandas as pd
import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
try:
    import matplotlib.pyplot as plt
except ImportError:
    plt = None

# ============================================================
# 🔧 自动生成的配置 - 请勿手动修改
# 生成时间: 2026-05-10 14:33:08
# ============================================================

# 📊 训练器配置
CSV_PATH = "dataset/data/processed/data.csv"
LABEL_COLUMN = "INTENSITY_CLASS"
TASK_TYPE = "classification"
TEST_SIZE = 0.2
VAL_SIZE = 0.1
RANDOM_STATE = 42
SAVE_SPLIT_DATA = True
SEQUENCE_LENGTH = 5

# 🚀 运行配置
HIDDEN_SIZES = [64, 32, 16]
NUM_EPOCHS = 100
LEARNING_RATE = 0.001

# ============================================================

# 设置中文字体支持
if plt is not None:
    plt.rcParams["font.sans-serif"] = ["SimHei"]
    plt.rcParams["axes.unicode_minus"] = False
else:
    print("警告：matplotlib 不可用，LSTM 损失曲线绘制将被跳过")


class LSTMModel(nn.Module):
    def __init__(self, input_size, hidden_sizes=[64, 32, 16], num_classes=None):
        super(LSTMModel, self).__init__()
        self.lstm = nn.LSTM(input_size, hidden_sizes[0], batch_first=True)
        if num_classes is not None:
            # 分类任务
            self.fc = nn.Linear(hidden_sizes[0], num_classes)
            self.softmax = nn.Softmax(dim=1)
        else:
            # 回归任务
            self.fc = nn.Linear(hidden_sizes[0], 1)

    def forward(self, x):
        lstm_out, _ = self.lstm(x)
        out = self.fc(lstm_out[:, -1, :])
        if hasattr(self, 'softmax'):
            out = self.softmax(out)
        return out


class Trainer:
    def __init__(
        self,
        csv_path=None,
        train_csv_path=None,
        test_csv_path=None,
        val_csv_path=None,
        label_column=None,
        model_name="lstm_model",
        task_type="regression",
        model_path=None,
        important_features=None,
        test_size=0.2,
        val_size=0.1,
        random_state=42,
        save_split_data=True,
        sequence_length=5,
    ):
        """初始化训练器

        Args:
            csv_path (str): 原始CSV数据文件路径（如果需要自动划分数据集）
            train_csv_path (str): 训练集CSV文件路径（如果使用预先划分的数据集）
            test_csv_path (str): 测试集CSV文件路径（如果使用预先划分的数据集）
            val_csv_path (str): 验证集CSV文件路径（如果使用预先划分的数据集）
            label_column (str): 标签列名
            model_name (str, optional): 模型名称. 默认为 "lstm_model"
            model_path (str, optional): 模型保存路径. 默认为 None
            important_features (list, optional): 重要特征列表. 默认为 None
            test_size (float): 测试集比例
            val_size (float): 验证集比例
            random_state (int): 随机种子
            save_split_data (bool): 是否保存划分后的数据集
            sequence_length (int): 序列长度
        """
        self.data_path = csv_path
        self.train_csv_path = train_csv_path
        self.test_csv_path = test_csv_path
        self.val_csv_path = val_csv_path
        self.label_col = label_column
        self.model_name = model_name
        self.model_path = model_path or f"train/models/{model_name}.pth"
        self.important_features = important_features
        self.test_size = test_size
        self.val_size = val_size
        self.random_state = random_state
        self.save_split_data = save_split_data
        self.sequence_length = sequence_length
        self.task_type = task_type

        # 获取项目根目录
        self.script_dir = os.path.dirname(os.path.abspath(__file__))
        self.root_dir = os.path.dirname(os.path.dirname(self.script_dir))
        self.processed_dir = os.path.join(self.root_dir, "dataset", "data", "processed")

        # 确保目录存在
        os.makedirs(os.path.join(self.root_dir, "train", "models"), exist_ok=True)
        os.makedirs(os.path.join(self.root_dir, "runs", "analysis"), exist_ok=True)
        os.makedirs(self.processed_dir, exist_ok=True)

        # 初始化设备
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

        # 初始化数据预处理器
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()

        # 训练记录
        self.losses = []

        # 初始化数据
        self.data = None
        self.X = None
        self.y = None
        self.X_train = None
        self.X_val = None
        self.X_test = None
        self.y_train = None
        self.y_val = None
        self.y_test = None
        self.model = None
        self.num_classes = None  # 分类任务的类别数

    def load_data(self):
        """加载和预处理数据"""
        # 检查是否提供了CSV文件路径
        if self.data_path:
            # 检查文件是否存在
            if not os.path.exists(self.data_path):
                # 尝试使用相对于项目根目录的路径
                absolute_path = os.path.join(self.root_dir, self.data_path)
                if os.path.exists(absolute_path):
                    print(f"找到文件: {absolute_path}")
                    self.data_path = absolute_path
                else:
                    raise FileNotFoundError(
                        f"找不到文件: {self.data_path} 或 {absolute_path}"
                    )

            print(f"使用原始数据集并自动划分: {self.data_path}")
            self._load_and_split_dataset(self.sequence_length)

            # 如果需要保存划分后的数据集
            if self.save_split_data:
                self._save_split_datasets()
        else:
            raise ValueError("必须提供原始CSV文件路径 (self.data_path 为空)")

    def _load_and_split_dataset(self, sequence_length=5):
        """加载原始数据集并划分"""
        # 读取CSV文件
        if self.data_path is None:
            raise ValueError("CSV文件路径不能为空")

        try:
            self.data = pd.read_csv(self.data_path)
        except Exception as e:
            raise ValueError(f"读取CSV文件失败: {str(e)}")

        # 显示数据列信息
        print("\n数据列信息:")
        print(self.data.columns.tolist())

        # 检查标签列是否存在
        if self.label_col not in self.data.columns:
            raise ValueError(
                f"标签列 '{self.label_col}' 不存在于数据文件中。可用的列: {self.data.columns.tolist()}"
            )

        # 检测是否包含中文字符
        def contains_chinese(text):
            if not isinstance(text, str):
                return False
            return any("\u4e00" <= char <= "\u9fff" for char in text)

        has_chinese_columns = any(
            contains_chinese(str(col)) for col in self.data.columns
        )

        # 识别和处理日期列
        date_columns = []
        if has_chinese_columns:
            # 检查包含"日期"或"时间"的列
            date_columns = [
                col
                for col in self.data.columns
                if "日期" in str(col) or "时间" in str(col)
            ]
        else:
            # 只对字符串/日期类型列尝试识别日期，避免将数值列误判为日期
            for col in self.data.columns:
                column_data = self.data[col]
                dtype_name = str(column_data.dtype)
                if not (
                    dtype_name.startswith("datetime")
                    or dtype_name == "object"
                    or dtype_name == "string"
                ):
                    continue

                if any(keyword in str(col).lower() for keyword in ["date", "time", "datetime", "timestamp"]):
                    try:
                        parsed = pd.to_datetime(column_data, errors="coerce")
                        if parsed.notna().sum() > len(column_data) * 0.8:
                            date_columns.append(col)
                    except:
                        continue

        # 处理日期列
        for date_col in date_columns:
            try:
                self.data[date_col] = pd.to_datetime(self.data[date_col])
                print(
                    f"处理日期列 '{date_col}': {self.data[date_col].min()} 至 {self.data[date_col].max()}"
                )
            except:
                print(f"警告：列 '{date_col}' 无法转换为日期格式")

        # 自动检测数值列（排除日期列）
        numeric_columns = []
        for col in self.data.columns:
            if col in date_columns:
                continue  # 跳过日期列
            if col == self.label_col or self.data[col].dtype in ["int64", "float64"]:
                numeric_columns.append(col)
            else:
                try:
                    self.data[col] = pd.to_numeric(self.data[col], errors="coerce")
                    na_count = pd.isna(self.data[col]).sum()
                    if na_count < len(self.data[col]):  # 如果不是全部为NA
                        numeric_columns.append(col)
                except:
                    continue

        # 处理标签列
        if self.task_type == "classification":
            # 分类任务：编码标签为数字
            self.data[self.label_col] = self.label_encoder.fit_transform(self.data[self.label_col])
            print(f"标签编码映射: {dict(zip(self.label_encoder.classes_, self.label_encoder.transform(self.label_encoder.classes_)))}")
        else:
            # 回归任务：转换为数值
            if self.data[self.label_col].dtype not in ["int64", "float64"]:
                self.data[self.label_col] = pd.to_numeric(self.data[self.label_col], errors="coerce")

        print(
            f"\n{self.label_col}范围: {self.data[self.label_col].min():.2f} - {self.data[self.label_col].max():.2f}"
        )

        # 确定特征列（只使用数值列，排除日期列）
        if self.important_features is None:
            self.important_features = [
                col
                for col in numeric_columns
                if col != self.label_col and col not in date_columns
            ]
            print(f"\n使用的特征列: {self.important_features}")

        # 分离特征和标签
        self.X = self.data[self.important_features]
        self.y = self.data[self.label_col]

        # 设置类别数（分类任务）
        if self.task_type == "classification":
            self.num_classes = len(self.label_encoder.classes_)
            print(f"类别数: {self.num_classes}")

        # 检查是否有缺失值
        null_mask = pd.isna(self.X)
        has_nulls = null_mask.to_numpy().any()
        if has_nulls:
            print("\n警告：数据中存在缺失值，将使用前一个有效值填充")
            self.X = self.X.ffill().bfill()

        # 标准化特征
        X_scaled = self.scaler.fit_transform(self.X.astype(float))

        # 创建序列数据
        sequences = []
        targets = []
        for i in range(len(X_scaled) - sequence_length):
            sequences.append(X_scaled[i : i + sequence_length])
            targets.append(self.y.iloc[i + sequence_length])

        if len(sequences) == 0:
            raise ValueError(
                f"数据长度({len(X_scaled)})小于序列长度({sequence_length})，无法创建序列。"
            )

        X_sequences = np.array(sequences)
        y_sequences = np.array(targets)

        # 首先划分出测试集
        X_train_val, X_test, y_train_val, y_test = train_test_split(
            X_sequences,
            y_sequences,
            test_size=self.test_size,
            random_state=self.random_state,
        )

        # 然后从剩余数据中划分出验证集
        val_ratio = self.val_size / (1 - self.test_size)
        X_train, X_val, y_train, y_val = train_test_split(
            X_train_val,
            y_train_val,
            test_size=val_ratio,
            random_state=self.random_state,
        )

        # 转换为PyTorch张量
        self.X_train = torch.FloatTensor(X_train).to(self.device)
        self.X_val = torch.FloatTensor(X_val).to(self.device)
        self.X_test = torch.FloatTensor(X_test).to(self.device)
        if self.task_type == "classification":
            self.y_train = torch.LongTensor(y_train).to(self.device)
            self.y_val = torch.LongTensor(y_val).to(self.device)
            self.y_test = torch.LongTensor(y_test).to(self.device)
        else:
            self.y_train = torch.FloatTensor(y_train).reshape(-1, 1).to(self.device)
            self.y_val = torch.FloatTensor(y_val).reshape(-1, 1).to(self.device)
            self.y_test = torch.FloatTensor(y_test).reshape(-1, 1).to(self.device)

        # 保存原始数据索引，用于保存划分后的数据集
        self.train_indices = list(
            range(sequence_length, sequence_length + len(y_train))
        )
        self.val_indices = list(
            range(
                sequence_length + len(y_train),
                sequence_length + len(y_train) + len(y_val),
            )
        )
        self.test_indices = list(
            range(
                sequence_length + len(y_train) + len(y_val),
                sequence_length + len(y_train) + len(y_val) + len(y_test),
            )
        )

        print(f"\n训练集形状: {self.X_train.shape}")
        print(f"验证集形状: {self.X_val.shape}")
        print(f"测试集形状: {self.X_test.shape}")
        print(f"序列长度: {sequence_length}")
        print(f"特征数量: {len(self.important_features)}")
        print(f"使用的特征: {self.important_features}")
        if date_columns:
            print(f"已排除的日期列: {date_columns}")

    def _save_split_datasets(self):
        """保存划分后的数据集到processed目录"""
        print("\n保存划分后的数据集...")

        if (
            not hasattr(self, "train_indices")
            or not hasattr(self, "val_indices")
            or not hasattr(self, "test_indices")
            or self.data is None
        ):
            raise ValueError("数据集尚未划分，无法保存")

        # 创建训练集、验证集和测试集DataFrame
        train_df = self.data.iloc[self.train_indices].copy()
        val_df = self.data.iloc[self.val_indices].copy()
        test_df = self.data.iloc[self.test_indices].copy()

        # 保存到processed目录
        train_path = os.path.join(self.processed_dir, "train.csv")
        val_path = os.path.join(self.processed_dir, "val.csv")
        test_path = os.path.join(self.processed_dir, "test.csv")

        train_df.to_csv(train_path, index=False)
        val_df.to_csv(val_path, index=False)
        test_df.to_csv(test_path, index=False)

        print(f"训练集已保存到: {train_path}")
        print(f"验证集已保存到: {val_path}")
        print(f"测试集已保存到: {test_path}")

    def _plot_loss(self):
        """绘制损失曲线"""
        if plt is None:
            print("警告：matplotlib 不可用，跳过LSTM损失曲线绘制")
            return

        plt.figure(figsize=(10, 6))
        plt.plot(self.losses)
        plt.title("LSTM训练损失曲线")
        plt.xlabel("迭代次数")
        plt.ylabel("损失值")
        plt.grid(True)

        # 保存损失曲线
        loss_curve_path = os.path.join(
            self.root_dir, "runs", "analysis", "lstm_loss_curve.png"
        )
        os.makedirs(os.path.dirname(loss_curve_path), exist_ok=True)
        plt.savefig(loss_curve_path)
        plt.close()
        print(f"损失曲线已保存至: {loss_curve_path}")

    def train(self, model, criterion, optimizer, num_epochs):
        """训练模型"""
        model.train()
        for epoch in range(num_epochs):
            # 训练模式
            model.train()

            # 训练集
            optimizer.zero_grad()
            outputs = model(self.X_train)
            loss = criterion(outputs, self.y_train)
            loss.backward()
            optimizer.step()

            # 验证集
            model.eval()
            with torch.no_grad():
                val_outputs = model(self.X_val)
                val_loss = criterion(val_outputs, self.y_val)

            self.losses.append(loss.item())

            if (epoch + 1) % 10 == 0:
                print(
                    f"Epoch [{epoch + 1}/{num_epochs}], Train Loss: {loss.item():.4f}, Val Loss: {val_loss.item():.4f}"
                )

    def evaluate(self, model):
        """评估模型性能"""
        model.eval()
        with torch.no_grad():
            y_pred = model(self.X_test)
            if self.task_type == "classification":
                # 分类：计算准确率
                _, predicted = torch.max(y_pred, 1)
                correct = (predicted == self.y_test).sum().item()
                accuracy = correct / len(self.y_test)
                print("\n模型评估指标:")
                print(f"准确率 (Accuracy): {accuracy:.4f}")
            else:
                # 回归：计算MSE、RMSE、MAE
                mse = nn.MSELoss()(y_pred, self.y_test)
                rmse = torch.sqrt(mse)
                mae = torch.mean(torch.abs(y_pred - self.y_test))
                print("\n模型评估指标:")
                print(f"均方误差 (MSE): {mse.item():.2f}")
                print(f"均方根误差 (RMSE): {rmse.item():.2f}")
                print(f"平均绝对误差 (MAE): {mae.item():.2f}")

    def save_model(self, model):
        """保存模型"""
        model_save_path = os.path.join(self.root_dir, "train", "models", "lstm.pth")
        os.makedirs(os.path.dirname(model_save_path), exist_ok=True)
        torch.save(model.state_dict(), model_save_path)
        print(f"模型已保存至: {model_save_path}")

    def predict(
        self,
        model_path="lstm.pth",
        predict_csv=None,
        output_name=None,
    ):
        """使用模型进行预测并保存结果

        Args:
            model_path (str): 模型文件路径
            predict_csv (str): 预测数据CSV文件路径，默认使用测试集
            output_name (str): 输出文件名
        """
        if self.important_features is None:
            raise ValueError("模型未训练，无法获取特征列表")

        # 设置默认值
        if predict_csv is None:
            predict_csv = self.test_csv_path or os.path.join(
                self.processed_dir, "test.csv"
            )

        if output_name is None:
            output_name = "lstm_predictions.csv"

        # 加载模型
        input_size = len(self.important_features)
        model = LSTMModel(input_size, num_classes=self.num_classes).to(self.device)
        if not os.path.isabs(model_path):
            model_path = os.path.join(self.root_dir, model_path)
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"找不到模型文件: {model_path}")

        model.load_state_dict(torch.load(model_path))
        model.eval()

        # 读取预测数据
        try:
            # 尝试使用相对于项目根目录的路径
            if not os.path.exists(predict_csv):
                absolute_path = os.path.join(self.root_dir, predict_csv)
                if os.path.exists(absolute_path):
                    predict_csv = absolute_path

            test_data = pd.read_csv(predict_csv)
        except Exception as e:
            raise ValueError(f"读取预测数据失败: {str(e)}")

        # 初始化变量
        true_values = None
        true_labels = None

        # 如果存在标签列，保存真实标签
        if self.label_col in test_data.columns:
            if self.task_type == "classification":
                true_labels = test_data[self.label_col].values
            else:
                try:
                    test_data[self.label_col] = (
                        test_data[self.label_col]
                        .replace("[\₹,]", "", regex=True)
                        .astype(float)
                    )
                    true_values = test_data[self.label_col].values
                except Exception as e:
                    print(f"警告：处理标签列时出错: {str(e)}")

        # 准备特征数据
        if self.important_features is None:
            test_features = (
                test_data.drop(columns=[self.label_col])
                if self.label_col in test_data.columns
                else test_data
            )
        else:
            # 检查是否所有重要特征都在测试数据中
            missing_features = [
                f for f in self.important_features if f not in test_data.columns
            ]
            if missing_features:
                print(f"警告：测试数据中缺少以下特征: {missing_features}")
                for feature in missing_features:
                    test_data[feature] = 0  # 使用0填充缺失的特征

            test_features = test_data[self.important_features]

        # 标准化特征
        test_features = self.scaler.transform(test_features)

        # 创建序列数据
        sequences = [
            test_features[i : i + self.sequence_length]
            for i in range(len(test_features) - self.sequence_length)
        ]
        if len(sequences) == 0:
            raise ValueError(
                f"测试数据长度({len(test_features)})小于序列长度({self.sequence_length})，无法创建序列。"
            )

        # 转换为PyTorch张量
        sequences = torch.FloatTensor(np.array(sequences)).to(self.device)

        # 进行预测
        with torch.no_grad():
            raw_predictions = model(sequences).cpu().numpy()

        if self.task_type == "classification":
            pred_indices = np.argmax(raw_predictions, axis=1)
            predictions = self.label_encoder.inverse_transform(pred_indices)
        else:
            predictions = raw_predictions.flatten()

        # 准备结果数据
        result_data = test_data.iloc[self.sequence_length :].copy()
        result_data["预测值"] = predictions

        # 如果有真实值，计算评估指标
        if self.task_type == "classification" and true_labels is not None:
            true_labels = true_labels[self.sequence_length :]
            accuracy = np.mean(predictions == true_labels)
            print("\n预测评估指标:")
            print(f"准确率 (Accuracy): {accuracy:.4f}")
        elif self.task_type != "classification" and true_values is not None:
            true_values = true_values[self.sequence_length :]
            mse = np.mean((predictions - true_values) ** 2)
            rmse = np.sqrt(mse)
            mae = np.mean(np.abs(predictions - true_values))

            print("\n预测评估指标:")
            print(f"均方误差 (MSE): {mse:.2f}")
            print(f"均方根误差 (RMSE): {rmse:.2f}")
            print(f"平均绝对误差 (MAE): {mae:.2f}")

        # 保存预测结果
        output_path = os.path.join(self.root_dir, "runs", "analysis", output_name)
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        result_data.to_csv(output_path, index=False)
        print(f"\n预测结果已保存至: {output_path}")

        return predictions

    def run(self, hidden_sizes=64, num_epochs=100, learning_rate=0.001):
        """运行完整的训练流程"""
        print("开始执行LSTM模型训练流程...")

        # 1. 加载数据
        print("\n1. 加载数据...")
        self.load_data()

        # 2. 创建模型
        print("\n2. 创建模型...")
        if self.important_features is None:
            raise ValueError("特征列表为空，无法创建模型")

        input_size = len(self.important_features)
        if self.task_type == "classification":
            model = LSTMModel(input_size, hidden_sizes, num_classes=self.num_classes)
            criterion = nn.CrossEntropyLoss()
        else:
            model = LSTMModel(input_size, hidden_sizes)
            criterion = nn.MSELoss()
        optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate)

        # 3. 训练模型
        print("\n3. 训练模型...")
        self.train(model, criterion, optimizer, num_epochs)

        # 4. 评估模型
        print("\n4. 评估模型...")
        self.evaluate(model)

        # 5. 绘制损失曲线
        print("\n5. 绘制损失曲线...")
        self._plot_loss()

        # 6. 保存模型
        print("\n6. 保存模型...")
        self.save_model(model)

        print("\n训练流程完成！")
        return model


if __name__ == "__main__":
    # 创建训练器实例
    trainer = Trainer(
        csv_path="dataset/data/processed/data.csv",
        label_column="INTENSITY_CLASS",
        task_type="classification",
        test_size=0.2,
        val_size=0.1,
        random_state=42,
        save_split_data=True,
        sequence_length=5,
    )

    # 运行训练流程
    model = trainer.run(
        hidden_sizes=[64],  # 隐藏层大小列表
        num_epochs=100,  # 训练轮数
        learning_rate=0.001,  # 学习率
    )

    # 使用训练好的模型进行预测
    print("\n开始预测新数据...")
    predictions = trainer.predict(
        model_path="train/models/lstm.pth",  # 使用固定的模型路径
        predict_csv="dataset/data/processed/test.csv",  # 使用测试数据
        output_name="lstm_predictions.csv",  # 预测结果将保存在 runs/analysis/ 目录下
    )
