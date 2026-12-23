# 文件名：game/zzz_universal_unlock.rpy
# 用途：无损存档的通用 Gallery / Replay / seen_image / seen_label 动态解锁插件
# 快捷键（避开 Shift+G 渲染器设置等 Ren'Py 内置热键）：
#   F10  切换解锁状态（ON / OFF）  — 参考 renpybox 常用键位
#   F9   显示 / 隐藏左上角状态 HUD（隐藏时 F10 依然有效）
#
# 说明：
#   1. 添加或删除本文件后，如遇旧逻辑残留，可清理 game/cache/ 目录后重启游戏。
#   2. 本脚本不修改 persistent 与普通存档，仅在内存中切换解锁判定。

init 1500 python:
    import gc

    # 使用下划线前缀保存状态，避免被 Ren'Py 写入存档或纳入回滚(rollback)
    if not globals().get("_ug_initialized", False):
        _ug_initialized = True
        _ug_unlock = False
        _ug_hud_visible = True
        _ug_gallery_backup = {}

        # 保存原始方法引用，防止重载脚本时重复套娃 Hook
        _ug_orig_seen_image = renpy.seen_image
        _ug_orig_seen_label = renpy.seen_label
        _ug_has_replay = hasattr(renpy.store, "Replay")
        if _ug_has_replay:
            _ug_orig_replay_get_sensitive = Replay.get_sensitive
            _ug_orig_replay_call = Replay.__call__

        def _ug_find_galleries():
            """扫描 store 与内存中的全部 Gallery 实例（去重）"""
            found = {}
            if not hasattr(renpy.store, "Gallery"):
                return []
            gallery_cls = renpy.store.Gallery

            # 优先扫描 store.__dict__（开销极小）
            for obj in list(renpy.store.__dict__.values()):
                if isinstance(obj, gallery_cls):
                    found[id(obj)] = obj

            # 兜底扫描 GC 对象，覆盖藏在自定义模块或容器里的 Gallery
            for obj in gc.get_objects():
                try:
                    if isinstance(obj, gallery_cls):
                        found[id(obj)] = obj
                except Exception:
                    pass

            return list(found.values())

        def _ug_apply_gallery_state(enable):
            """可逆地清空/恢复 Gallery 按钮与图片条件"""
            galleries = _ug_find_galleries()
            unlocked_btn_count = 0

            for g in galleries:
                buttons = getattr(g, "buttons", None)
                if buttons is None:
                    continue
                btn_iter = buttons.values() if isinstance(buttons, dict) else buttons

                for btn in btn_iter:
                    if not (hasattr(btn, "conditions") and hasattr(btn, "images")):
                        continue

                    btn_key = (id(g), id(btn))
                    if enable:
                        if btn_key not in _ug_gallery_backup:
                            img_conds = [list(getattr(img, "conditions", [])) for img in btn.images]
                            _ug_gallery_backup[btn_key] = (list(btn.conditions), img_conds)
                        btn.conditions = []
                        for img in btn.images:
                            if hasattr(img, "conditions"):
                                img.conditions = []
                        unlocked_btn_count += 1
                    else:
                        if btn_key in _ug_gallery_backup:
                            orig_btn_cond, orig_img_conds = _ug_gallery_backup.pop(btn_key)
                            btn.conditions = orig_btn_cond
                            for img, cond in zip(btn.images, orig_img_conds):
                                if hasattr(img, "conditions"):
                                    img.conditions = cond

            return len(galleries), unlocked_btn_count

        def _ug_toggle():
            """切换全局动态解锁开关"""
            global _ug_unlock
            _ug_unlock = not _ug_unlock
            g_count, b_count = _ug_apply_gallery_state(_ug_unlock)

            if _ug_unlock:
                renpy.notify("画廊解锁: ON (Gallery: {}, Buttons: {})".format(g_count, b_count))
            else:
                renpy.notify("画廊解锁: OFF (已恢复原始条件)")

            renpy.restart_interaction()

        def _ug_toggle_hud():
            """切换左上角 HUD 显示"""
            global _ug_hud_visible
            _ug_hud_visible = not _ug_hud_visible
            renpy.restart_interaction()

        # ----------------------------------------------------------------
        # Hook 1: renpy.seen_image / renpy.seen_label（适配手写自定义画廊）
        # ----------------------------------------------------------------
        def _ug_seen_image(*args, **kwargs):
            if _ug_unlock:
                return True
            return _ug_orig_seen_image(*args, **kwargs)

        def _ug_seen_label(*args, **kwargs):
            if _ug_unlock:
                return True
            return _ug_orig_seen_label(*args, **kwargs)

        renpy.seen_image = _ug_seen_image
        renpy.seen_label = _ug_seen_label

        # ----------------------------------------------------------------
        # Hook 2: Replay（官方剧情回放）
        # ----------------------------------------------------------------
        if _ug_has_replay:
            def _ug_replay_get_sensitive(self):
                if _ug_unlock:
                    return True
                return _ug_orig_replay_get_sensitive(self)

            def _ug_replay_call(self):
                if not _ug_unlock:
                    return _ug_orig_replay_call(self)
                orig_locked = getattr(self, "locked", None)
                self.locked = False
                try:
                    return _ug_orig_replay_call(self)
                finally:
                    self.locked = orig_locked

            Replay.get_sensitive = _ug_replay_get_sensitive
            Replay.__call__ = _ug_replay_call

    # 优先挂载到 always_shown_screens（主菜单、画廊界面、剧情内均可显示与响应快捷键）
    # 对不支持 always_shown_screens 的老版本 Ren'Py 回退到 overlay_screens
    if hasattr(config, "always_shown_screens"):
        if "_ug_hud" not in config.always_shown_screens:
            config.always_shown_screens.append("_ug_hud")
    else:
        if "_ug_hud" not in config.overlay_screens:
            config.overlay_screens.append("_ug_hud")


# ====================================================================
# 独立悬浮 HUD（零外部素材依赖，不阻挡游戏正常点击）
# ====================================================================
init 1500 screen _ug_hud():
    zorder 999
    modal False

    # 绑定无冲突快捷键：F10 切换解锁，F9 隐藏/显示浮窗
    key "K_F10" action Function(_ug_toggle)
    key "K_F9" action Function(_ug_toggle_hud)

    if _ug_hud_visible:
        frame:
            pos (12, 12)
            padding (6, 4)
            background Solid("#000000aa")

            hbox:
                spacing 6

                if _ug_unlock:
                    textbutton "Unlock: ON (F10)":
                        action Function(_ug_toggle)
                        background Solid("#2ecc71cc")
                        hover_background Solid("#27ae60ee")
                        padding (8, 3)
                        text_size 14
                        text_color "#ffffff"
                else:
                    textbutton "Unlock: OFF (F10)":
                        action Function(_ug_toggle)
                        background Solid("#555555cc")
                        hover_background Solid("#777777ee")
                        padding (8, 3)
                        text_size 14
                        text_color "#eeeeee"

                textbutton "×":
                    action Function(_ug_toggle_hud)
                    background Solid("#00000000")
                    hover_background Solid("#ffffff22")
                    padding (4, 3)
                    text_size 14
                    text_color "#bbbbbb"

