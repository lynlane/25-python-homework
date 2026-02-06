Trae IDE 使用的是基于 JSON 的 function call 格式，具体结构如下：

```json
{
  "toolcall": {
    "thought": "这里是思考过程，对用户可见",
    "name": "工具名称",
    "params": {
      "参数1": "值1",
      "参数2": "值2"
    }
  }
}
```

其中：
- `toolcall`: 固定的根字段
- `thought`: 可选字段，用于描述执行该工具的思考过程，会显示给用户
- `name`: 必需字段，指定要调用的工具名称
- `params`: 必需字段，包含工具所需的参数

可用的工具列表包括：search、architecture-analyzer、Skill、SearchCodebase、Glob、LS、Grep、Read、WebSearch、RunCommand、CheckCommandStatus、StopCommand、GetDiagnostics、DeleteFile、Edit、Write、TodoWrite、OpenPreview

每个工具都有特定的参数要求，例如使用 `Read` 工具读取文件时：

```json
{
  "toolcall": {
    "thought": "读取配置文件以了解项目设置",
    "name": "Read",
    "params": {
      "file_path": "绝对文件路径"
    }
  }
}
```

这种格式设计清晰，便于理解和使用。如果你想在当前项目中实现类似的功能调用机制，可以参考这种 JSON 结构。