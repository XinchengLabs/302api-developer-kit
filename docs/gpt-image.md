# GPT Image 文生图示例

[图片生成接口](https://302api.com/docs#images) · [不同尺寸与质量的价格实测](https://302api.com/guides/image-api-pricing/) · [示例源码](../examples/python/generate_image.py)

先[获取 Key 并检查模型权限](api-test.md)。在仓库根目录用 Bash 运行以下示例。最后一行会向 `POST /v1/images/generations` 提交一次**付费**生图请求。

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export IMAGE_MODEL_ID=gpt-image-2.6-flare
python examples/python/generate_image.py "一座雪夜亮着灯的木屋，远处是深蓝色松林，水彩插画"
```

默认参数为 `size="1024x1024"`、`quality="low"`、`n=1` 和 `output_format="png"`。替换提示词即可生成不同内容。调整尺寸或质量前，先查所选模型支持的组合和计费项。

## 确认结果

- 终端会打印保存路径。示例解码 `b64_json`、检查 PNG 文件头，再把图片写入当前目录下的 `302api-*.png`，每次使用新文件名。
- 只有图片文件落盘后，才算完成这个示例。用控制台调用记录核对本次费用。图片费用不能套用纯文本验算器。
- 超时、解码失败或没有图片时，先查[图片错误说明](https://302api.com/docs#image-errors)与调用记录。重复执行可能产生新费用，脚本已关闭自动重试。
