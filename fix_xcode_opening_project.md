# Xcode 打开 Godot 导出 iOS 项目异常排查与修复记录

本文档记录 `strikers1945-godot-hd`（Godot 导出的 iOS Xcode 工程）在 Xcode 中打开异常、无法进入项目设置/签名页以及编译失败的根因与完整修复内容，便于后续复盘或重新导出工程时参考。

---

## 一、问题现象与根因汇总

本次问题由 **两部分原因叠加** 引起：

1. **点击左侧项目根节点只显示蓝色 `PROJECT` 图标 + `Open with Xcode` 按钮，看不到 `General / Signing & Capabilities / Build Settings`**：
   - **直接根因**：本机 macOS 的 Xcode 全局偏好设置（`com.apple.dt.Xcode`）中存在一条覆盖项：
     ```text
     IDEEditorOpenAsFileTypeDefaults = {
         "com.apple.xcode.project" = "IDEQuickLookEditor.Editor";
     }
     ```
     导致 Xcode 把所有 `.xcodeproj`（`com.apple.xcode.project`）默认以 **Quick Look 预览器** 打开，而不是 **Project Editor**。
   - **叠加因素**：工程内部 `project.xcworkspace/contents.xcworkspacedata` 的自引用写法非标准，且 `xcuserdata` 缓存记录了上次 Quick Look 的打开状态。

2. **真机编译失败（`"strikers1945-godot-hd" requires a provisioning profile`）及其他工程配置隐患**：
   - `project.pbxproj` 中 `ProvisioningStyle = Automatic` 与 `CODE_SIGN_STYLE = "Manual"` 互相冲突，且存在占位的假 Team ID `0000000000` 和空的 `PROVISIONING_PROFILE = ""`。
   - `.xcscheme` 中的 `BlueprintIdentifier`（`A340BDFEBCA49239A941883D`）与 `project.pbxproj` 中真实 Target ID（`D0BCFE3318AEBDA2004A7AAE`）不匹配，且默认以 `Release`（`Apple Distribution`）运行。
   - `MoltenVK.xcframework/Info.plist` 声明了磁盘上已删除的 `macos` / `tvos` 平台切片。
   - `IPHONEOS_DEPLOYMENT_TARGET = 12.0` 低于 `libMoltenVK.a` 编译版本（iOS 13.0），且残留已废弃的 `VALID_ARCHS`。
   - `Info.plist` 限制了 `iphone-performance-gaming-tier` 设备能力，且包含空字符串的相机/相册/麦克风权限描述。

---

## 二、本机 Xcode 全局偏好与缓存清理（终端命令）

### 1. 删除 Xcode 对 `.xcodeproj` 的 Quick Look 覆盖
```bash
defaults delete com.apple.dt.Xcode IDEEditorOpenAsFileTypeDefaults
```
- **修改前**：`defaults read com.apple.dt.Xcode IDEEditorOpenAsFileTypeDefaults` 返回：
  ```text
  {
      "com.apple.xcode.project" = "IDEQuickLookEditor.Editor";
  }
  ```
- **修改后**：该键值已移除，Xcode 恢复使用默认的 **Project Editor** 打开 `.xcodeproj`。

### 2. 清理工程内 Xcode 界面状态缓存
```bash
rm -rf strikers1945-godot-hd.xcodeproj/project.xcworkspace/xcuserdata
```
- 清除旧的 `UserInterfaceState.xcuserstate`（避免重启 Xcode 后恢复之前的 Quick Look 标签页状态）。

---

## 三、修改的工程文件清单与具体内容

共修改了工程目录下的 **5 个文件**：

1. `strikers1945-godot-hd.xcodeproj/project.xcworkspace/contents.xcworkspacedata`
2. `strikers1945-godot-hd.xcodeproj/xcshareddata/xcschemes/strikers1945-godot-hd.xcscheme`
3. `strikers1945-godot-hd.xcodeproj/project.pbxproj`
4. `MoltenVK.xcframework/Info.plist`
5. `strikers1945-godot-hd/strikers1945-godot-hd-Info.plist`

以下为每个文件的具体改动详情：

---

### 文件 1：`strikers1945-godot-hd.xcodeproj/project.xcworkspace/contents.xcworkspacedata`

**目的**：将内部 workspace 的自引用格式改为标准 Xcode 写法 `self:`。

```diff
 <?xml version="1.0" encoding="UTF-8"?>
 <Workspace
    version = "1.0">
    <FileRef
-      location = "self:strikers1945-godot-hd.xcodeproj">
+      location = "self:">
    </FileRef>
 </Workspace>
```

---

### 文件 2：`strikers1945-godot-hd.xcodeproj/xcshareddata/xcschemes/strikers1945-godot-hd.xcscheme`

**目的**：
- 修正 4 处 `BlueprintIdentifier`，使其指向 `project.pbxproj` 中真实的 `PBXNativeTarget` ID（`D0BCFE3318AEBDA2004A7AAE`）；
- 将 `TestAction`、`LaunchAction`、`AnalyzeAction` 的默认构建配置从 `Release` 改为 `Debug`（保留 `ProfileAction` 和 `ArchiveAction` 为 `Release`），便于直接连接 iPhone 真机调试运行。

```diff
-               BlueprintIdentifier = "A340BDFEBCA49239A941883D"
+               BlueprintIdentifier = "D0BCFE3318AEBDA2004A7AAE"
```
（上述替换应用于 `BuildAction`、`TestAction`、`LaunchAction`、`ProfileAction` 共 4 处。）

```diff
    <TestAction
-      buildConfiguration = "Release"
+      buildConfiguration = "Debug"
...
    <LaunchAction
-      buildConfiguration = "Release"
+      buildConfiguration = "Debug"
...
    <AnalyzeAction
-      buildConfiguration = "Release">
+      buildConfiguration = "Debug">
```

---

### 文件 3：`strikers1945-godot-hd.xcodeproj/project.pbxproj`

**目的**：
- 消除 `Automatic` 与 `Manual` 签名模式冲突；
- 清除假占位 Team ID `0000000000` 及空 `PROVISIONING_PROFILE`，让 Xcode 正常使用自动签名并由开发者在 **Signing & Capabilities** 选择自己的 Team；
- 统一 `CODE_SIGN_IDENTITY` 为 `Apple Development`（避免自动签名下 `Release` 与 `Apple Distribution` 冲突）；
- 将 `IPHONEOS_DEPLOYMENT_TARGET` 从 `12.0` 提升至 `13.0`（匹配 `libMoltenVK.a` 的最低 iOS 13.0 要求，消除链接版本警告）；
- 移除已废弃的 `VALID_ARCHS = "arm64 x86_64";`。

具体修改点：

#### (1) `PBXProject` → `TargetAttributes`
```diff
 				TargetAttributes = {
 					D0BCFE3318AEBDA2004A7AAE = {
-						DevelopmentTeam = 0000000000;
-						
 						ProvisioningStyle = Automatic;
 						SystemCapabilities = {
 						};
 					};
 				};
```

#### (2) Project 级 `Debug` / `Release` 配置
```diff
-				CODE_SIGN_IDENTITY = "Apple Distribution";
-				"CODE_SIGN_IDENTITY[sdk=iphoneos*]" = "Apple Distribution";
+				CODE_SIGN_IDENTITY = "Apple Development";
+				"CODE_SIGN_IDENTITY[sdk=iphoneos*]" = "Apple Development";
```
```diff
-				IPHONEOS_DEPLOYMENT_TARGET = 12.0;
+				IPHONEOS_DEPLOYMENT_TARGET = 13.0;
```

#### (3) Target 级 `Debug` / `Release` 配置
```diff
-				CODE_SIGN_IDENTITY = "Apple Distribution";
-				"CODE_SIGN_IDENTITY[sdk=iphoneos*]" = "Apple Distribution";
-				CODE_SIGN_STYLE = "Manual";
-				CONFIGURATION_BUILD_DIR = "$(BUILD_DIR)/$(CONFIGURATION)$(EFFECTIVE_PLATFORM_NAME)";
-				DEVELOPMENT_TEAM = 0000000000;
+				CODE_SIGN_IDENTITY = "Apple Development";
+				"CODE_SIGN_IDENTITY[sdk=iphoneos*]" = "Apple Development";
+				CODE_SIGN_STYLE = Automatic;
+				CONFIGURATION_BUILD_DIR = "$(BUILD_DIR)/$(CONFIGURATION)$(EFFECTIVE_PLATFORM_NAME)";
+				DEVELOPMENT_TEAM = "";
```
```diff
-				IPHONEOS_DEPLOYMENT_TARGET = 12.0;
+				IPHONEOS_DEPLOYMENT_TARGET = 13.0;
```
```diff
 				CURRENT_PROJECT_VERSION = 5.0.0;
-				PROVISIONING_PROFILE = "";
 				TARGETED_DEVICE_FAMILY = "1,2";
-				VALID_ARCHS = "arm64 x86_64";
 				WRAPPER_EXTENSION = app;
```

> 注：在 Xcode 的 **Signing & Capabilities** 选择开发者团队后，Xcode 会自动把 `DEVELOPMENT_TEAM = "";` 更新为你实际选择的 Team ID。

---

### 文件 4：`MoltenVK.xcframework/Info.plist`

**目的**：磁盘上 `MoltenVK.xcframework/` 只包含 `ios-arm64`、`ios-arm64_x86_64-simulator`、`ios-arm64_x86_64-maccatalyst` 三个目录，删除 `Info.plist` 中声明但实际不存在的 3 个切片条目，避免框架校验异常。

删除的 3 个缺失切片：
- `macos-arm64_x86_64`
- `tvos-arm64_x86_64-simulator`
- `tvos-arm64_arm64e`

保留的 3 个有效切片：
- `ios-arm64`
- `ios-arm64_x86_64-simulator`
- `ios-arm64_x86_64-maccatalyst`

---

### 文件 5：`strikers1945-godot-hd/strikers1945-godot-hd-Info.plist`

**目的**：
- 解除 `iphone-performance-gaming-tier` 对机型的过严限制，改为通用 `arm64`；
- 移除空字符串的相机、相册、麦克风权限声明（游戏未使用且空描述会导致提审/校验报错）。

```diff
 	<key>UIRequiredDeviceCapabilities</key>
 	<array>
-		<string>iphone-performance-gaming-tier</string>
+		<string>arm64</string>
 	</array>
-	<key>NSCameraUsageDescription</key>
-	<string></string>
-	<key>NSPhotoLibraryUsageDescription</key>
-	<string></string>
-	<key>NSMicrophoneUsageDescription</key>
-	<string></string>
 	<key>UIRequiresFullScreen</key>
```

---

## 四、后续复用注意事项

1. 如果之后再次在 Xcode 里不小心把项目根节点点成 Quick Look 预览界面：
   - 可直接在 Xcode 左侧项目节点上 **右键 → Open As → Project Editor**；
   - 或执行 `defaults delete com.apple.dt.Xcode IDEEditorOpenAsFileTypeDefaults` 后重启 Xcode。
2. 如果之后使用 Godot 重新导出 iOS 工程，Godot 会覆盖 `.xcodeproj` 目录，建议在 Godot 的 iOS 导出预设里直接填写正确的 **App Store Team ID**，并清空手动签名/Profile UUID 字段，再按上述清单检查即可。
