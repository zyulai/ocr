# PDF -> Markdown (via SiliconFlow GLM-4.5V)

## 快速开始

1. 安装依赖（建议使用虚拟环境）
```bash
pip install -r requirements.txt
```

2. 配置环境变量（支持 `.env` 文件，项目会自动读取）
```
SILICONFLOW_API_KEY=你的_API_Key
SILICONFLOW_API_BASE=https://api.siliconflow.cn/v1
SILICONFLOW_MODEL=zai-org/GLM-4.5V
```

也可以使用示例文件快速创建：
```bash
cp env.example .env
```

说明：
- 可以在系统环境变量中设置，也可以在项目根目录创建 `.env` 文件设置上述变量。
- `SILICONFLOW_API_BASE` 为可配置 Base URL（默认 `https://api.siliconflow.cn/v1`）。

3. 运行（仅需传入 PDF 绝对路径或相对路径）
```bash
python -m src.main /abs/path/to/file.pdf
```

输出：
- `outputs/images/<pdf_basename>/page_0001.webp` 等分页图像
- `outputs/markdown_pages/<pdf_basename>/page_0001.md` 等分页 Markdown
- `outputs/<pdf_basename>.merged.md` 合并后的 Markdown

## 注意
- 默认使用 `pypdfium2` 渲染，DPI=250，图片格式=webp，长边限制=2000px。
- 如果 PDF 页数较多，首次运行耗时会较长。
- 若响应失败，会在该页输出 `[UNSURE: ...]` 占位，方便后续重跑或人工校对。

## 代码格式化与导入排序
- 使用 isort 对导入进行分组与排序（不会改变缩进风格）：
```bash
python -m pip install isort
python -m isort src
```

## 开源准备
- 已提供 `.gitignore`，默认忽略 `outputs/`、缓存与虚拟环境等。
- 建议在发布前移除或替换任何敏感文件，仅保留 `.env`（不提交到版本库）。

## 许可证
本项目采用 MIT License，详见根目录 `LICENSE` 文件。
