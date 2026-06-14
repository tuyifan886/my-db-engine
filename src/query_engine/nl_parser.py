"""自然语言转SQL模块"""

import re
from openai import OpenAI


class NaturalLanguageParser:
    """自然语言查询解析器"""

    def __init__(self, api_key=None):
        self.use_api = False
        if api_key:
            self.client = OpenAI(
                api_key=api_key,
                base_url="https://api.deepseek.com"
            )
            self.use_api = True
            print("✓ 已启用 DeepSeek API 模式")
        else:
            print("⚠ 未配置 API Key，使用规则匹配模式")

    def parse_to_sql(self, natural_language, table_name, columns):
        if self.use_api:
            return self._parse_with_api(natural_language, table_name, columns)
        else:
            return self._parse_with_rules(natural_language, table_name, columns)

    def _parse_with_api(self, natural_language, table_name, columns):
        columns_str = ", ".join(columns)
        prompt = f"""你是一个SQL生成助手。表名是 {table_name}，列有：{columns_str}。

请将以下自然语言问题转换为SQL查询语句。只输出SQL，不要输出其他内容。

问题：{natural_language}

SQL："""

        try:
            response = self.client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": "你是一个SQL生成助手，只输出SQL语句。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0
            )
            sql = response.choices[0].message.content.strip()
            sql = sql.replace('```sql', '').replace('```', '').strip()
            return sql
        except Exception as e:
            print(f"API调用失败: {e}")
            return self._parse_with_rules(natural_language, table_name, columns)

    def _parse_with_rules(self, natural_language, table_name, columns):
        nl = natural_language.lower()

        # ========== 聚合函数 ==========
        if "最高" in nl:
            if "年龄" in nl:
                return f"SELECT MAX(age) FROM {table_name}"
            return f"SELECT MAX(score) FROM {table_name}"

        if "最低" in nl:
            if "年龄" in nl:
                return f"SELECT MIN(age) FROM {table_name}"
            return f"SELECT MIN(score) FROM {table_name}"

        if "平均" in nl:
            if "年龄" in nl:
                return f"SELECT AVG(age) FROM {table_name}"
            return f"SELECT AVG(score) FROM {table_name}"

        if "总和" in nl:
            if "年龄" in nl:
                return f"SELECT SUM(age) FROM {table_name}"
            return f"SELECT SUM(score) FROM {table_name}"

        if "总数" in nl or "多少" in nl:
            return f"SELECT COUNT(*) FROM {table_name}"

        # ========== 复合条件 ==========
        match = re.search(r'分数(?:>|大于)\s*(\d+).*?(北京|上海|广州|深圳|成都|武汉|西安|杭州)', nl)
        if match:
            score = match.group(1)
            city = match.group(2)
            return f"SELECT * FROM {table_name} WHERE score > {score} AND city = '{city}'"

        match = re.search(r'年龄(?:>|大于)\s*(\d+).*?(北京|上海|广州|深圳|成都|武汉|西安|杭州)', nl)
        if match:
            age = match.group(1)
            city = match.group(2)
            return f"SELECT * FROM {table_name} WHERE age > {age} AND city = '{city}'"

        # ========== 简单条件 ==========
        match = re.search(r'分数(?:>|大于)\s*(\d+)', nl)
        if match:
            return f"SELECT * FROM {table_name} WHERE score > {match.group(1)}"

        match = re.search(r'分数(?:<|小于)\s*(\d+)', nl)
        if match:
            return f"SELECT * FROM {table_name} WHERE score < {match.group(1)}"

        match = re.search(r'年龄(?:>|大于)\s*(\d+)', nl)
        if match:
            return f"SELECT * FROM {table_name} WHERE age > {match.group(1)}"

        match = re.search(r'年龄(?:<|小于)\s*(\d+)', nl)
        if match:
            return f"SELECT * FROM {table_name} WHERE age < {match.group(1)}"

        # ========== 城市查询 ==========
        cities = ['北京', '上海', '广州', '深圳', '成都', '武汉', '西安', '杭州']
        for city in cities:
            if city in nl:
                return f"SELECT * FROM {table_name} WHERE city = '{city}'"

        # ========== 排序 ==========
        if "从高到低" in nl or "降序" in nl:
            if "年龄" in nl:
                return f"SELECT * FROM {table_name} ORDER BY age DESC"
            return f"SELECT * FROM {table_name} ORDER BY score DESC"

        if "排序" in nl:
            if "年龄" in nl:
                return f"SELECT * FROM {table_name} ORDER BY age ASC"
            return f"SELECT * FROM {table_name} ORDER BY score ASC"

        # ========== 默认 ==========
        return f"SELECT * FROM {table_name} LIMIT 10"