# v3: ONE MAP PER EDITOR RUN (map comes from the command line, no load_level call). Time-based waits; warm-up for shader compilation; report is also written if the editor exits early.
import unreal, os, json, traceback, time, atexit
PROJ_DIR = os.path.dirname(unreal.Paths.get_project_file_path())
TAG = os.environ.get('NPC_MAP', 'L_Showcase'); WARMUP = float(os.environ.get('NPC_WARMUP', '150'))
OUT = (os.environ.get('NPC_RENDER_DIR') or os.path.join(os.path.dirname(PROJ_DIR), 'renders')).replace('\\', '/')
SAVED = os.path.join(unreal.Paths.project_saved_dir(), 'NPCRenders').replace('\\', '/')
for _d in (OUT, SAVED): os.makedirs(_d, exist_ok=True)
_PF = open(SAVED + '/capture_progress.txt', 'a', buffering=1)
def log(m):
    unreal.log('[NPCCapture] ' + m)
    try: _PF.write(time.strftime('%H:%M:%S ') + m + '\n')
    except Exception: pass
REPORT = {'map': TAG, 'shots': [], 'errors': [], 'finished': False, 'out_dir': OUT}
def write_report():
    REPORT['missing'] = [p for p in REPORT['shots'] if not os.path.exists(p)]
    for d in (OUT, SAVED):
        try: json.dump(REPORT, open(f'{d}/capture_report_{TAG}.json', 'w'), indent=1)
        except Exception: log('could not write report to ' + d)
def _bye():
    if not REPORT['finished']:
        REPORT['errors'].append('editor exited before the capture finished'); log('PYTHON/EDITOR EXITING EARLY (atexit) - writing partial report'); write_report()
atexit.register(_bye)
log(f'capture script started: map={TAG} warmup={WARMUP}s output={OUT}')
def uws(): return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
def world(): return uws().get_editor_world()
def shot(name):
    path = f'{OUT}/{name}.png'
    if os.path.exists(path): os.remove(path)
    unreal.SystemLibrary.execute_console_command(world(), f'HighResShot 1920x1080 filename="{path}"'); log('shot requested: ' + name); return path
def cam(loc, rot): uws().set_level_viewport_camera_info(unreal.Vector(*loc), unreal.Rotator(*rot))
def take(name, loc, rot, settle=2.0):
    # generator: yields waits in seconds; appends the screenshot path to the report
    cam(loc, rot); yield settle; p = shot(name); REPORT['shots'].append(p)
    for _ in range(40):
        yield 0.5
        if os.path.exists(p) and os.path.getsize(p) > 1000: break
def steps():
    log(f'current world: {world().get_name()}')
    t0 = time.time(); log(f'warm-up {WARMUP:.0f}s (shader compilation on first run)...')
    while time.time() - t0 < WARMUP:
        yield 5.0; log(f'warm-up {time.time() - t0:.0f}s')
    EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    npcs = sorted([a for a in EAS.get_all_level_actors() if a.get_class().get_name().startswith('BP_NPC_')], key=lambda a: a.get_actor_location().x)
    REPORT['npc_count'] = len(npcs); log(f'{len(npcs)} BP_NPC actors found')
    if not npcs:
        REPORT['errors'].append(f'no BP_NPC_* actors in {TAG} (world {world().get_name()})'); return
    xs = [a.get_actor_location().x for a in npcs]; cx = (min(xs) + max(xs)) / 2; span = max(xs) - min(xs) + 300
    for nm in ['wide_a'] + (['wide_b'] if TAG == 'L_AnimationGallery' else []):
        yield from take(f'{TAG}_{nm}', (cx, 900 + span * 0.35, 190), (-6, -90, 0))
        if nm == 'wide_a' and TAG == 'L_AnimationGallery': yield 6.0                 # frames 6 s apart must differ if animations play
    if TAG == 'L_Showcase':
        for a in npcs:
            n = a.get_class().get_name().replace('BP_NPC_', '').replace('_C', ''); l = a.get_actor_location()
            for view, (dx, dy, yaw) in (('front', (0, 230, -90)), ('three_quarter', (-150, 190, -52))):
                yield from take(f'{TAG}_{n}_{view}', (l.x + dx, l.y + dy, l.z + 30), (-3, yaw, 0))
    else:
        CLIPS = ['Idle', 'Walk', 'Run', 'TurnLeft90', 'TurnRight90', 'Interact', 'Jump']            # spawned left-to-right in this order
        for i, a in enumerate(npcs):
            l = a.get_actor_location(); yield from take(f'{TAG}_{CLIPS[i] if i < len(CLIPS) else i}', (l.x, l.y + 260, l.z + 30), (-3, -90, 0))
    yield 2.0
G = steps(); STATE = {'until': 0.0, 'handle': None, 'n': 0}
def finish():
    REPORT['finished'] = True; write_report(); log(f"finished: {len(REPORT['shots'])} shots, {len(REPORT['errors'])} errors, missing {len(REPORT['missing'])}")
    try: unreal.unregister_slate_post_tick_callback(STATE['handle'])
    except Exception: pass
    unreal.SystemLibrary.execute_console_command(world(), 'QUIT_EDITOR')
def tick(dt):
    STATE['n'] += 1
    if time.time() < STATE['until']: return
    try: STATE['until'] = time.time() + float(next(G))
    except StopIteration: finish()
    except Exception:
        REPORT['errors'].append('steps: ' + traceback.format_exc()[-700:]); log('exception in capture steps: ' + traceback.format_exc()[-300:]); finish()
try:
    STATE['handle'] = unreal.register_slate_post_tick_callback(tick); log('tick callback registered')
except Exception:
    REPORT['errors'].append('register: ' + traceback.format_exc()[-500:]); REPORT['finished'] = True; write_report(); unreal.SystemLibrary.execute_console_command(world(), 'QUIT_EDITOR')
