# 家庭版影视订阅 · GitHub 自动更新

把作者的原始订阅抓下来，按规则删掉磁力/网盘/短剧/动漫聚合/擦边站，再发布成**固定地址**。
配好一次，之后每天自动跑，TVBox 里那个地址永远不用换。

> **本仓库订阅地址（TVBox 填这个）**
> ```
> https://cdn.jsdelivr.net/gh/2Eason-Lee/family-tv@main/easytv.json
> ```

---

## 一、先说清楚它解决什么

| | 作者的原址 | 你这套 |
|---|---|---|
| 更新 | 作者手动改，你刷新跟着变 | 每天自动抓，自动裁剪 |
| 地址 | — | 固定不变，填一次终身用 |
| 内容 | 124 个站全量 | 约 90 个，删掉磁力/网盘/短剧/动漫 |

**它不能解决的**：某个采集站服务器自己挂了、域名换了作者没修，那还是会打不开——这跟配置无关，是对方站的问题。

---

## 二、10 分钟配置步骤

### 1. 建仓库

1. 登录 GitHub，右上角 `+` → **New repository**
2. 名字随便，比如 `family-tv`
3. **必须选 Public**（私有仓库的 raw 链接要 token，TVBox 读不了）
4. 勾选 `Add a README file` → **Create repository**

### 2. 传三个文件

网页上传有个坑：**不能一次拖一整个文件夹**，要按路径建。最省事的做法是逐个新建：

**文件 A：`scripts/build.py`**
- 仓库页 → `Add file` → `Create new file`
- 文件名栏输入 `scripts/build.py`（输入斜杠会自动建目录）
- 把 `scripts/build.py` 的内容整段粘进去 → Commit

**文件 B：`.github/workflows/update.yml`**
- 同样 `Create new file`，文件名输 `.github/workflows/update.yml`
- 粘贴 `update.yml` 的内容 → Commit

**文件 C（可选）：`easytv.json`**
- 可以先不放，第一次跑完会自动生成。想立刻能用就传一份现有的上去。

> 如果你在电脑上操作，直接 `git clone` 后把这三个文件丢进对应目录再 push，比网页快得多。

### 3. 开权限

仓库 → `Settings` → `Actions` → `General` → 最下面 **Workflow permissions** 选 **Read and write permissions** → Save。
（不开这个，自动提交会失败。）

### 4. 手动跑第一次

仓库 → `Actions` 标签 → 左边 `更新家庭版订阅` → 右边 **Run workflow** → 绿色按钮。
等 1 分钟左右，出现绿色对勾就好了。这时仓库根目录会多出 `easytv.json`。

---

## 三、TVBox 里填哪个地址

生成好之后，有两条路，**推荐第二条**：

**1）GitHub raw（能通但国内有时慢）**
```
https://raw.githubusercontent.com/2Eason-Lee/family-tv/main/easytv.json
```

**2）jsDelivr 加速（国内快，推荐）**
```
https://cdn.jsdelivr.net/gh/2Eason-Lee/family-tv@main/easytv.json
```
jsDelivr 会缓存约 12 小时，所以它比仓库里的版本最多晚半天，对看剧没影响。

删掉仓库或改成私有，这两个地址就失效了。

---

## 四、改规则（唯一需要动的地方）

打开 `scripts/build.py`，顶部有 4 个列表：

```python
DROP_KEYWORDS = ["磁力", "网盘", "云盘", "短剧", "朝鲜族", "动漫"]
DROP_KEYS     = ["可可影视", "VIP兔", "厂长影视", ...]
FORCE_KEEP    = ["配置中心"]
ADULT_WORDS   = ["伦理", "里番", "福利", ...]
```

- **想把网盘加回来**：从 `DROP_KEYWORDS` 里删掉 `"网盘"` 和 `"云盘"` 两项。
- **想保留某个影视站**：把它从 `DROP_KEYS` 里删掉。
- **发现作者新增了不想给小孩看的站**：把它的 key 加进 `DROP_KEYS`（key 就是订阅里 `"key"` 字段的值，不是显示名）。
- 改完 Commit，下次跑就生效；想立刻生效就去 Actions 页面手动 Run 一次。

---

## 五、几个容易踩的坑

1. **UA 不能改**。上游按 User-Agent 风控，`Mozilla/...` 会直接返回 `access denied by file access rule`，脚本里写死的 `okhttp/3.12.0` 别动。
2. **定时任务可能延迟**。GitHub 的 cron 在高峰期会晚几分钟到十几分钟，属正常。
3. **60 天不活动会被暂停**。但这个工作流自己每天提交，等于自动保活，不用管。
4. **免费额度**：public 仓库的 Actions 不计费，随便跑。
5. **别把私有信息写进去**。仓库是公开的，脚本里别放你的网盘 cookie 之类的东西——cookie 是存在播放器本地的，跟这个仓库无关。

---

## 六、跑起来之后你还要做什么

基本不用管了。唯一要留意的是：**作者新增站点会按关键词自动进出**，偶尔去 `Actions` 看一眼日志，会打印每天删了哪些站、为什么删，方便你校正规则。

某天发现某个站打不开了，先别怀疑配置——多半是对方服务器的事，等作者修或者换一个站就行。
