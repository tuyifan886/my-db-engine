"""生成测试数据"""

import csv
import random
import os

def generate_students_csv(filename, num_rows):
    """生成学生数据 CSV"""
    names = ['张伟', '王芳', '李强', '刘洋', '陈静', '赵磊', '周敏', '吴涛', '郑丽', '张三', '李四', '钱五', '周六', '宋七', '王八', '白九', '姜十']
    cities = ['北京', '上海', '广州', '深圳', '成都', '武汉', '西安', '杭州']

    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        # 写入表头
        writer.writerow(['id', 'name', 'age', 'score', 'city'])

        for i in range(1, num_rows + 1):
            # 强制第1行是100分，方便测试排序
            if i == 1:
                score = 100
            elif i == 2:
                score = 99
            else:
                score = random.randint(60, 98)

            row = [
                i,
                random.choice(names),
                random.randint(18, 25),
                score,
                random.choice(cities)
            ]
            writer.writerow(row)

    print(f"✓ 生成了 {num_rows} 行数据到 {filename}")

if __name__ == "__main__":
    generate_students_csv('large.csv', 100000)
    print("数据生成完成！")