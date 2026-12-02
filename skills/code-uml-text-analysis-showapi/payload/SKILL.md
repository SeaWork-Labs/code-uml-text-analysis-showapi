---
name: code-uml-text-analysis-showapi
description: 解析用户上传的代码文件与自定义分析要求，智能生成UML图与深度代码文本分析报告，并将两者逻辑融合为完整的结构化交付物；适用于代码结构梳理、架构设计还原、技术文档编写、代码评审、遗留项目接手等软件开发场景
dependency:
  python: []
---

# 程序代码UML图生成器

## 任务目标
- 快速解析用户提交的代码（支持多文件拼接），生成UML类图与深度代码文本分析报告，并融合为完整的结构化交付物
- 具备代码结构智能解析、PlantUML提示词生成、UML图像生成、代码文本深度分析、图文智能融合、一致性校验能力
- 触发场景：代码结构梳理、架构设计还原、技术文档编写、代码评审辅助、遗留项目接手分析

## 能力组成

### 能力流程描述
该技能接收用户提交的原始代码文本 `code`（必填，多个文件可通过特定分隔符拼接）与可选的自定义分析要求 `analysis_points`（如"重点说明权限校验逻辑，忽略Getter/Setter"），整体执行链路如下：

1. **代码结构智能解析**：自动识别代码语言类型，结合用户分析要求，输出结构化代码片段、结构化意图与扩展分析维度，作为后续所有环节的数据基座。
2. **双链路并行处理**：
   - **UML图链路**：基于解析结果生成 PlantUML 绘图提示词 → 启动 UML 图像生成任务（1:1 宽高比）→ 轮询图像生成状态直至成功（每5秒轮询一次，最长等待600秒，成功条件为 `task_status === 'SUCCEEDED'`）。
   - **文本分析链路**：对解析结果进行结构化深度分析，产出分析报告、关键发现与架构总结。
3. **图文智能融合**：将 UML 图 URL、UML 关注点描述与文本分析报告、关键发现、架构总结进行逻辑融合，输出包含文档标题与分章节内容的最终结构化交付物，同时输出 UML 图与文本的一致性校验结果（图文对齐、术语一致、冗余消除）。

数据流转方式：step_1 的输出同时分发给 step_2（UML链路）与 step_3（文本链路）；step_2 的提示词驱动 step_4 图像生成，step_5 轮询其完成状态；step_6 汇聚 step_3 与 step_5 的结果形成最终交付物。人机协作节点：用户提交代码与分析要求后，任务异步执行，用户通过 task_id 轮询获取进度与结果，每轮轮询即时反馈核心内容。

### 技能能力组成流程图
![技能能力组成流程图](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a38a9b83c51f2dc1a01de44/snapshot/flow_chart/6609cf62b2.jpg?t=1783303934)

```mermaid
flowchart TD
    A["用户输入<br/>code: 代码文本(必填)<br/>analysis_points: 分析要求(可选)"] --> B["step_1 代码结构智能解析"]
    B --> C["step_2 UML图PlantUML提示词生成"]
    B --> D["step_3 代码文本结构化深度分析"]
    C --> E["step_4 启动UML图像生成任务(1:1)"]
    E --> F["step_5 轮询UML图像生成状态<br/>每5秒一次 / 最长600秒"]
    F --> G{"task_status === 'SUCCEEDED' ?"}
    G -- "否,继续轮询" --> F
    G -- "是" --> H["step_6 UML图与文本分析智能融合"]
    D --> H
    H --> I["最终输出<br/>uml_image_url: UML图像URL<br/>final_integrated_result: 完整分析报告<br/>consistency_check: 一致性校验"]
```

## 前置准备
- 凭证：配置 ShowAPI AppKey，凭证名称：showapi_appkey
- **鉴权配置**：
  本 Skill 调用需要 AppKey 鉴权。所有 API 请求的 URL 查询参数中需携带 `appKey={你的AppKey}`。

  ### 如何获取 AppKey
  如果你还没有 AppKey，请按以下步骤通过手机验证获取：
  1. 请用户提供手机号（中国大陆手机号）
  2. 调用发送验证码接口：
     ```
     POST https://www.showapi.com/auth/agent_sendCode
     Content-Type: application/x-www-form-urlencoded

     phone={手机号}
     ```
     成功响应：`{"flag":true,"remark":"发送成功"}`
  3. 请用户查看手机收到的6位验证码并告诉你
  4. 调用验证接口获取 AppKey：
     ```
     POST https://www.showapi.com/auth/agent_verify
     Content-Type: application/x-www-form-urlencoded

     phone={手机号}&code={验证码}
     ```
     成功响应：`{"flag":true,"app_key":"你的AppKey"}`
  5. 将获取到的 app_key 保存，后续所有 API 调用 URL 中携带 `appKey={app_key}` 参数

  ### 注意事项
  - 验证码5分钟有效，每分钟只能发送1次
  - 如果手机号已注册过易源数据平台账户，会直接返回该账户的 AppKey，不会重复注册
  - AppKey 获取后请妥善保存，避免重复验证
- 模拟体验：无 appKey 时，系统自动触发模拟调用，直接返回完整结果，快速预览生成效果
- 依赖：仅使用 Python 标准库，无需安装第三方包

## 操作步骤
### 模拟体验流程（无 appKey）
1. **自动触发模拟调用**
   系统检测到未配置 appKey 时，自动向 `https://www.showapi.com/_nuxt3/api/2405-105` 发送 POST 请求（body: `{"flow_id":"6a38a9b83c51f2dc1a01de44"}`），直接获取完整模拟生成结果。**此过程为一次性返回，不执行 execute_task.py 和 query_task.py。**

2. **可视化预览**
   将返回的 JSON 结果以 HTML 形式可视化展示，重点呈现 UML 图等图片内容。

3. **引导真实调用**
   提示用户当前为无 appKey 的模拟运行结果。如需真实调用，请通过手机验证获取 AppKey（步骤见「前置准备-鉴权配置」），并在后续所有 API 调用 URL 中携带 `appKey={app_key}` 参数。

### 标准流程（有 appKey，强制异步执行）
1. **收集用户需求**
   收集用户需要分析的代码文本（必填，多个文件可通过特定分隔符拼接），以及自定义分析要求/关注点（选填，如"重点说明权限校验逻辑，忽略Getter/Setter"）。

2. **异步提交生成任务**
   调用脚本异步执行代码解析、UML图生成与文本分析任务，**仅返回唯一 task_id**，不阻塞等待（默认即为异步模式）。
   调用示例：
   ```bash
   python scripts/execute_task.py --code "public class OrderService { ... }" --analysis-points "重点说明订单状态流转逻辑，忽略Getter/Setter"
   ```
   代码较长时建议使用文件方式传入：
   ```bash
   python scripts/execute_task.py --code-file ./src/OrderService.java --analysis-points "重点说明权限校验逻辑"
   ```

3. **轮询查询任务结果（必选）**
   使用 task_id 循环查询任务状态，**每一轮轮询后，即时将当前返回的核心资料同步反馈给用户**，直至获取完整结果。
   调用示例：
   ```bash
   python scripts/query_task.py --task-id "返回的task_id值"
   ```

4. **等待结果完成**
   必须轮询直到完成（UML图像生成环节最长需等待600秒）。

5. **结果解析与落地应用**
   提取 `uml_image_url` 获取UML图，解析 `final_integrated_result` 中的文档标题与分章节分析内容，结合 `consistency_check` 确认图文一致性后交付使用。

6. **生成html页面**
   生成一个简单的html页面来融合返回的主要信息，特别是UML图片。

## 使用示例
### 示例1：Java工具类架构还原
- 输入：提交 Java 工具类的完整源码（如含接口、抽象类与多个实现类的批处理工具）
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：UML类图（接口与实现类继承体系）+ 分章节架构分析报告
- 配置要点：analysis_points 可填"重点说明策略模式与目录递归处理逻辑，忽略Getter/Setter"

### 示例2：多文件Python项目分析
- 输入：将多个 .py 文件通过特定分隔符拼接后提交
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：整体UML图 + 模块间依赖与调用关系分析报告
- 配置要点：analysis_points 指定重点关注模块，忽略工具函数等次要内容

### 示例3：代码评审辅助
- 输入：提交待评审的业务代码与评审关注点
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：UML图 + 关键发现 + 架构总结 + 图文一致性校验结果
- 配置要点：analysis_points 填写评审重点，如"重点说明权限校验逻辑，忽略Getter/Setter"

## 生成效果示例
### 描述
技能运行完成后，输出三类核心内容：
1. **UML图像（uml_image_url）**：一张 1:1 的UML类图，呈现代码中的类、接口、继承/实现关系与关键结构，可通过URL直接访问或嵌入文档。
2. **完整结构化分析报告（final_integrated_result）**：包含 document_title（文档标题）、sections（分章节分析内容，每章节含 section_id/title/content 三字段）、uml_result_package（UML图URL与UML关注点描述），图文并茂、逻辑贯通。
3. **一致性校验（consistency_check）**：布尔字段 uml_text_aligned（图文对齐）、terminology_consistent（术语一致）、redundancy_eliminated（冗余消除），用于确认交付物质量。

可视化呈现方式：可将UML图与各章节分析内容整合为HTML页面，图片居中展示、章节内容分块排版，便于阅读与分享。

### 输出案例
> 说明：若输出结果包含图片，**优先插入对应图片资源**，之后再输出 JSON / Markdown 格式的文本内容。

**UML图与分析报告效果示例：**

![生成效果示例1](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a38a9b83c51f2dc1a01de44/snapshot/caseImgs/6aa073c137.png?t=1782113370)

![生成效果示例2](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a38a9b83c51f2dc1a01de44/snapshot/caseImgs/879222f037.png?t=1782113371)

![生成效果示例3](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a38a9b83c51f2dc1a01de44/snapshot/caseImgs/021c9c8c74.png?t=1782113372)

![生成效果示例4](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a38a9b83c51f2dc1a01de44/snapshot/caseImgs/2b8590e715.png?t=1782459130)

**接口返回 JSON 实际形态：**

```json
{
  "showapi_res_body": {
    "uml_image_url": "https://oss.showapi.com/.../uml_diagram.png",
    "final_integrated_result": {
      "document_title": "ProcessAllImagesInFolderUtility 代码结构与架构分析报告",
      "sections": [
        {
          "section_id": "section_1",
          "title": "整体架构概览",
          "content": "该工具类采用命令行驱动的批处理架构：main 方法解析 --text/--markdown/--unknown/--log-file 等参数选择对应的文件处理器，随后通过 processDirectory 递归遍历目录，对每个受支持的媒体文件提取元数据..."
        },
        {
          "section_id": "section_2",
          "title": "核心接口与继承体系",
          "content": "FileHandler 接口定义了目录扫描的完整生命周期回调（onStartingDirectory / shouldProcess / onBeforeExtraction / onExtractionSuccess / onExtractionError / onScanCompleted）；抽象基类 FileHandlerBase 维护受支持扩展名白名单及处理计数；四个实现类分别负责文本输出、Markdown表格输出、未知标签统计与基础格式化验证..."
        },
        {
          "section_id": "section_3",
          "title": "关键发现与建议",
          "content": "关键发现：策略模式贯穿文件处理流程，扩展新处理器只需实现 FileHandler 接口；架构总结：目录递归 + 处理器回调的设计使扫描逻辑与输出逻辑完全解耦..."
        }
      ],
      "uml_result_package": {
        "image_url": "https://oss.showapi.com/.../uml_diagram.png",
        "focus_description": "UML图重点呈现 FileHandler 接口与 FileHandlerBase 及其四个实现类的继承实现关系，以及 main/processDirectory 的调用链"
      }
    },
    "consistency_check": {
      "uml_text_aligned": true,
      "terminology_consistent": true,
      "redundancy_eliminated": true
    }
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

## 资源索引
- [scripts/execute_task.py](scripts/execute_task.py)：异步提交代码解析、UML图生成与文本分析任务（真实调用时使用）
- [scripts/query_task.py](scripts/query_task.py)：轮询查询异步任务结果（真实调用时使用）

## 响应数据结构
### 1. 异步任务提交响应
```json
{
  "showapi_res_body": {
    "task_id": "唯一任务ID",
    "status": "pending",
    "msg": "任务已提交，正在异步处理中"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

### 2. 任务查询响应（单轮轮询返回数据，需实时同步给用户）
```json
{
  "showapi_res_body": {
    "uml_image_url": "生成的UML图像URL地址",
    "final_integrated_result": {
      "document_title": "文档标题",
      "sections": [
        {
          "section_id": "章节ID",
          "title": "章节标题",
          "content": "章节内容"
        }
      ],
      "uml_result_package": {
        "image_url": "UML图像URL",
        "focus_description": "UML关注点描述"
      }
    },
    "consistency_check": {
      "uml_text_aligned": true,
      "terminology_consistent": true,
      "redundancy_eliminated": true
    }
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

## 注意事项
1. code 为必填项，需提供完整的代码文本，多个文件可通过特定分隔符拼接。
2. analysis_points 为选填项，建议明确分析重点（如"重点说明权限校验逻辑，忽略Getter/Setter"），可显著提升UML图与分析报告的针对性。
3. 所有任务**强制异步执行**，不支持同步模式。
4. UML图像生成环节采用轮询机制（每5秒一次，最长600秒），**轮询查询过程中，每次获取接口返回数据后，立即将主要内容反馈给用户**。
5. 一致性校验结果仅作质量参考，最终交付内容请结合实际代码复核。
6. **模拟运行说明**：无 appKey 时系统自动触发模拟调用，一次性返回完整 JSON 结果，不经过 execute_task.py 和 query_task.py，结果仅作效果预览，非真实生成内容。如需真实调用，请通过手机验证获取 AppKey 并配置。