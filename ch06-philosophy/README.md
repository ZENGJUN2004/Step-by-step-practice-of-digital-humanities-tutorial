# 第 6 章 哲学人文 · 练习

本章对应教材 6.1 哲学概念体系、6.2 知识图谱、6.3 思想谱系。
用"存在主义哲学概念知识图谱"作为入门动手项目，建立"概念—人物—关系"图谱方法的基本手感。

## 练习 6-A  存在主义哲学概念知识图谱

- **对应内容**：6.1 哲学概念体系、6.2 知识图谱
- **工具**：默认离线版 `6a_knowledge_graph_lite.py`（纯 Python 力导向布局 + 内联 SVG/JS）；原版 `6a_philosophy_graph.html` 用 D3 CDN
- **难度**：基础（30 分钟）

### 目标

把 10 位哲学家 + 20 个哲学概念组织成 30 节点、50 边的小型知识图谱，
边分三类：`influenced`（影响）、`opposed`（反对）、`inherited`（继承）。

### 产出物

- `output/philosophy_graph.html`（内联 SVG 力导向图，浏览器直接打开）
- `output/concept_degrees.csv`（节点度数表）
- `data/concepts.json`（30 节点 + 50 边的数据源，可替换）
- 一段分析小结（写在 `report.md`）

### 运行

```bash
# 离线版（推荐，零依赖）
python 6a_knowledge_graph_lite.py
# 浏览器打开 output/philosophy_graph.html

# 原版：直接打开 6a_philosophy_graph.html（需联网加载 D3 CDN）
```

交互：点击节点高亮邻居、按边类型筛选；节点坐标由脚本预计算，每次运行一致。

> 离线版没有滚轮缩放与实时拖拽重排。若要这些交互，请用 D3 原版或按下方进阶导入 Neo4j。

### 数据说明

- `data/concepts.json`：`nodes`（id/name/type/label/era）+ `edges`（source/target/type/note）
- `type` 取值：`person`（圆形，蓝）/ `concept`（方形，橙）
- 边类型：`influenced`（青实线）/ `opposed`（红虚线）/ `inherited`（紫实线）

### 可修改

- 直接改 HTML 里 `var DATA = {...}`（已内嵌数据，离线可改）
- 或替换 `data/concepts.json` 并改为外部加载（见下方进阶）
- 增删节点/边：保持 `edges` 引用的 `source/target` 在 `nodes` 中存在

### 进阶：外部加载数据

把 HTML 中 `var DATA = {...}` 替换为：

```javascript
var DATA = null;
d3.json("../data/concepts.json").then(function(d) {
  DATA = d;
  // 把下方"力导向布局"及之后的代码包进这个 then 回调
});
```

> 注意：用 `file://` 打开时浏览器会拦截本地 XHR，需起一个静态服务器，例如：
> `python -m http.server 8000` 后访问 `http://localhost:8000/6a_philosophy_graph.html`。

### 进阶：Neo4j（可选）

如果课程要求用图数据库，可把同一份数据导入 Neo4j：

1. 安装 Neo4j（`https://neo4j.com/`），默认用户名密码 `neo4j/neo4j`。
2. 在 Cypher Shell 中执行：

```cypher
// 节点
CREATE (n:Philosopher {name:'克尔凯郭尔', era:'1813-1855'}),
       (c:Concept {name:'此在', label:'Dasein'});
// 关系
MATCH (a:Philosopher{name:'克尔凯郭尔'}),(b:Philosopher{name:'海德格尔'})
CREATE (a)-[:INFLUENCED {note:'个体生存焦虑启发海德格尔'}]->(b);
```

3. 用 Neo4j Browser 的力导向布局查看；或把 `data/concepts.json` 用
   `neo4j-admin import` 批量导入（需先转 CSV）。
4. 查询示例：

```cypher
MATCH (a)-[r]->(b) WHERE r.note IS NOT NULL
RETURN a.name, type(r), b.name;
```

> Neo4j 仅作可视化与查询的替代方案，本练习默认用 D3.js 即可完成全部目标。

## 评分

见 `../common/rubric.md`。
