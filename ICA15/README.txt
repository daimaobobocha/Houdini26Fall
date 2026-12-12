ICA15 — Fire Flipbook

打开 ICA15.hipnc，播放范围为 90–170 帧（24 fps）。
内部节点均保留 Houdini 默认名称。

cache/source：原始模拟缓存。
cache/loop：81 帧循环缓存，已启用磁盘读取。
textures：5 张 EXR，均为 9×9 格。
颜色、发光、运动法线为 4608×4608（每格 512×512）；
MDC 采用 Labs 默认半尺寸 2304×2304（每格 256×256）。
preview/ICA15.gif：可直接查看的动画预览。

纹理：
ICA15_FC.exr：最终颜色 + Alpha。
ICA15_EC.exr：发光颜色 + Alpha（不含深度）。
ICA15_MDC1.exr、ICA15_MDC2.exr：多方向光照数据。
ICA15_MVN.exr：运动向量及打包法线。

Houdini 22 的 Labs OpenGL 深度通道在本机发生崩溃，已禁用。
其余通道已实际渲染并合成导出；Unreal 的可选深度混合不可使用。
当前教育版生成的渲染带有 Education Edition 标记。

修改模拟后，依次重新缓存 filecache1 和 filecache2，再导出贴图。
otls/ICA15_compat.hda 仅修复本机 Labs 的加载回调语法错误。
保留此整个文件夹，保证相对路径缓存和贴图可用。

按第二份课堂文字记录制作。原记录含口误，采用 90–170 共 81 帧；
循环节点以 171 作为周期终点。渲染启用色调映射以保留火焰细节。

Unreal 部分已按要求放在相邻的 HoudiniTesting 工程内（UE 5.6）。
打开 HoudiniTesting.uproject，在内容浏览器进入 ICA15，打开 ICA15_Demo。
关卡左侧是平面 Flipbook 材质，右侧是朝向相机的 Niagara Sprite。
两者均以 24 fps 循环播放 9×9 共 81 帧，周期为 3.375 秒。
按 Play 可从展示相机观看；编辑器视口请启用 Realtime。
关卡没有修改原工程的默认启动地图。

UE 资源路径：
/Game/ICA15/ICA15_Demo
/Game/ICA15/Niagara/NS_ICA15_Fire
/Game/ICA15/Materials/MI_ICA15_Plane
/Game/ICA15/Materials/MI_ICA15_Niagara
/Game/ICA15/Textures（5 张导入贴图）
演示材质使用 FC 的颜色与 Alpha；其余贴图已导入供进一步制作使用。
内部 Houdini 节点和 UE 材质表达式节点均没有额外自定义命名。

unreal/ICA15_Unreal.png：UE 实际关卡预览。
unreal/ICA15_Submission.jpg：作业提交用截图，包含 Unreal 编辑器界面及运行中的火焰。
unreal/validation.json：保存并重新加载后的资源引用检查。
unreal/runtime_validation.json：Play-in-editor 中 Niagara 正常激活的检查。
unreal/loop_validation.json：Niagara 连续 244 帧测试，无空帧、无重叠。
Niagara 生命周期增加 0.0001 秒容差，避免浮点误差在循环边界提早杀死粒子。
