# runs the kit's import script inside UnrealEditor-Cmd and then quits the editor
import unreal, os, runpy, traceback
kit = os.path.dirname(os.path.dirname(os.path.abspath(unreal.Paths.get_project_file_path())))
try:
    runpy.run_path(os.path.join(os.path.dirname(unreal.Paths.get_project_file_path()), 'Scripts', 'import_npc_pack.py'), run_name='__main__')
except BaseException:
    unreal.log_error('[NPCTest] import wrapper exception:\n' + traceback.format_exc())
finally:
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    unreal.SystemLibrary.execute_console_command(w, 'QUIT_EDITOR')
