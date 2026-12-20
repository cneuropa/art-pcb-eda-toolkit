# EDA API 速查与踩坑

结论：调 EDA API 前先读本机签名，禁止凭记忆拼参数。`lceda-pro doc api --class-name <类名> --method-name <方法名>` 是本机权威，官方文档只作补充。本页收录跨版本稳定的规则与本机实测项；遇到本页与本机 `doc api` 输出冲突，以本机输出为准。

## 四条铁律

1. **先读签名再写 JS**。读全参数类型、返回类型、备注，再调用。签名没查到就停止生成，不猜。
2. **`Promise<...>` 必 `await`**。漏 `await` 拿到的是 Promise 对象，后续判断必然错。
3. **枚举取成员，不写裸数字**。层用 `EPCB_LayerId.TOP`，文档类型用 `EDMT_EditorDocumentType.PCB`。裸数字在版本间含义会变。
4. **单位分域**。PCB 坐标单位是 mil，1mm≈39.37；原理图单位是 10mil，1mm≈3.937。混用会差 10 倍。

## 文档状态门禁

PCB 接口要有活动 PCB 文档，原理图接口要有活动原理图页。建工程后必须先打开，否则图元接口返回错误或 null。

```javascript
const project = await eda.dmt_Project.getCurrentProjectInfo();
if (!project) return '工程未打开：先 openProject';
const doc = await eda.dmt_SelectControl.getCurrentDocumentInfo();
if (doc?.documentType !== EDMT_EditorDocumentType.PCB) return '活动文档不是 PCB';
```

## 异步写入屏障

Source 类写入进持久化队列即返回 `ok:true`，磁盘与画布各自异步刷新。下一步依赖什么就等对应屏障，不要混用，也不要每次小写入都等一次。

| 下一步依赖 | 屏障 |
|---|---|
| 磁盘 `.eprj3` 最新（关工程／交接／外部读文件） | `eda.sch_SourceDocument.waitForPersistReady({ projectId })` |
| 画布派生数据（网表／DRC／区域查询／飞线） | `eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 })` |
| 建／删／移／拷后的工程树 | `eda.dmt_Project.waitForReady(projectUuid, timeoutMs)` |
| `openDocument` 后的文档可用 | `eda.dmt_EditorControl.waitForDocumentReady(tabId, timeoutMs)` |

`waitForAllDocsConsistent` 只在原理图编辑器活动时有效，其他编辑器返回 `ok:false`、`timeout:false`、零耗时，含义是"不可用"，不是"超时"。云工程 `waitForPersistReady` 返回 `{ notApplicable: true }`，按成功处理。

## 六图层导入：图片转矢量图元

本机 EDA 4.1.128 已提供 `eda.pcb_MathPolygon.convertImageToComplexPolygon`，可直接把图层 PNG 描摹成复杂多边形，再按层创建填充。铜层与阻焊层只接受矢量轮廓，不能直接塞 PNG 位图。

```typescript
convertImageToComplexPolygon(
  imageBlob: Blob, imageWidth: number, imageHeight: number,
  tolerance?: number,        // 0–1
  simplification?: number,   // 0–1
  smoothing?: number,        // 0–1.33
  despeckling?: number,      // 0–5
  whiteAsBackgroundColor?: boolean,
  inversion?: boolean,
): Promise<IPCB_ComplexPolygon | undefined>
```

- 描摹结果用 `getSourceStrictComplex()` 读分块源数据，空结果返回 `undefined`。
- 复杂多边形用 `eda.pcb_MathPolygon.splitPolygon()` 拆成单多边形，再逐块按物理层建图元。
- `eda.pcb_MathPolygon.traceImage()` 是 v5 起的新接口，输出 SVG path 与预览；本机 4.1.128 不可用，不要调用。
- 描摹会话结束调 `eda.pcb_MathPolygon.disposeTrace()` 释放 worker 与像素缓存。

## 文件落盘与回读

- `eda.sys_FileSystem.saveFileToFileSystem(uri, file, fileName?)`：`uri` 以 `/` 结尾当目录；目标文件已存在时返回 `false` 且不覆盖。重导出先 `deleteFileInFileSystem`，再逐个检查返回布尔值。只能写项目目录内。
- 导出 API 可能返回 `File`／`Blob`，过 JSON 回传先用 `FileReader.readAsDataURL` 转 base64。
- 落盘后列目录核对文件名和大小，`ok:true` 不等于文件存在。

## 失败处置

| 现象 | 判断 | 处理 |
|---|---|---|
| `ok:true` 但业务没发生 | 脚本跑完，不等于业务成功 | 读 `value.passed`、`results` 布尔、磁盘产物 |
| `REQUEST_TIMEOUT` | 代码未被中断，结果可能迟到 | 先查会话状态与磁盘文件，不急着重试 |
| 接口稳定失败且调用与签名一致 | 可能被权限或版本拦下 | 告知用户，不自行改签名绕过 |
| 文档里查不到的方法 | 对本机不存在 | 停止，不猜 |

## 工具选择

本机已装 `easyeda-gateway` 语义工具（工程／原理图／PCB／导出／检查等 13 个），优先用语义工具；CLI `lceda-pro invoke` 用于语义工具未覆盖的图元级操作和批量脚本。两者操作同一个编辑器，不要并行写同一份文档。

## 参考索引

- 本机权威：`lceda-pro doc api`、`lceda-pro doc format`、`lceda-pro format validate`。
- 官方在线 API 文档：https://easyeda.github.io/easyeda-api-skill/
- 官方 API 参考仓库：https://github.com/easyeda/easyeda-api-skill
- 设计文件源格式另在 https://github.com/easyeda/easyeda-format-skill ，不属于本页范围。
