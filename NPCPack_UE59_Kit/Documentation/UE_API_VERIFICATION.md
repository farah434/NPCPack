# Unreal API verification (what was and was not checked)

Method: every `unreal.*` symbol and editor-property name used by Scripts/import_npc_pack.py was extracted from the source; entries below marked VERIFIED were found in Epic's published documentation or Epic staff guidance during this review. Everything else is **UNVERIFIED** - it comes from memory of the 5.x API and has never been executed in Unreal Engine 5.9.

## Checked against Epic documentation
| Symbol | Evidence / finding |
|---|---|
| SingleAnimationPlayData | Epic Python API (5.0/5.1): fields anim_to_play, saved_looping, saved_playing, saved_position, saved_play_rate; defaults are False/False/0.0 -> script now sets them explicitly |
| SkeletalMeshEditorSubsystem | Epic Python API: import_lod, get_lod_count documented; EditorSkeletalMeshLibrary.import_lod is marked DEPRECATED in favour of this subsystem |
| EditorSkeletalMeshLibrary | documented, but import_lod/create_physics_asset/regenerate_lod are deprecated - used only as fallback |
| FbxImportUI | Epic Python API lists create_physics_asset, import_mesh, automated_import_should_detect_type, original_import_type; other option names NOT individually checked |
| SystemLibrary | execute_console_command with the editor world: snippet given by an Epic staff member on the Epic forum (not in API reference) |
| UnrealEditorSubsystem | get_editor_world used in the same Epic staff snippet |

## Behaviour changes found and fixed in v3
- Interchange became the default FBX importer in UE 5.5 and ignores legacy FbxImportUI options from Python; fix: `Interchange.FeatureFlags.Import.FBX False` (console command at script start + `[ConsoleVariables]` in DefaultEngine.ini). Source: Epic forum threads incl. a staff reply.
- SingleAnimationPlayData defaults to not looping / not playing / rate 0: v2 would have produced frozen characters. Fixed.
- EditorSkeletalMeshLibrary LOD/physics functions deprecated: subsystem used first.
- EditorLevelLibrary spawn/new_level are older APIs: EditorActorSubsystem / LevelEditorSubsystem used first (fallback kept).
- Normal maps are OpenGL (named _Normal_OpenGL); Unreal expects DirectX, so `flip_green_channel` is set on import.

## Unverified symbols used (top-level `unreal.` names)
`AnimationMode`, `AnimationMode.ANIMATION_SINGLE_NODE`, `AssetImportTask`, `AssetToolsHelpers`, `AssetToolsHelpers.get_asset_tools`, `BlendMode`, `BlendMode.BLEND_MASKED`, `Blueprint`, `BlueprintFactory`, `Character`, `ComponentMobility`, `ComponentMobility.MOVABLE`, `DirectionalLight`, `EditorAssetLibrary`, `EditorLevelLibrary`, `EditorLevelLibrary.new_level`, `EditorLevelLibrary.spawn_actor_from_class`, `EditorLoadingAndSavingUtils`, `EditorLoadingAndSavingUtils.save_current_level`, `EditorSkeletalMeshLibrary`, `EditorSkeletalMeshLibrary.create_physics_asset`, `EditorSkeletalMeshLibrary.import_lod`, `FBXImportType`, `FBXImportType.FBXIT_ANIMATION`, `FbxImportUI`, `LightComponent`, `Material`, `MaterialEditingLibrary`, `MaterialExpressionComponentMask`, `MaterialExpressionTextureSample`, `MaterialExpressionTextureSampleParameter2D`, `MaterialFactoryNew`, `MaterialInstanceConstant`, `MaterialInstanceConstantFactoryNew`, `MaterialProperty`, `MaterialProperty.MP_AMBIENT_OCCLUSION`, `MaterialProperty.MP_BASE_COLOR`, `MaterialProperty.MP_EMISSIVE_COLOR`, `MaterialProperty.MP_METALLIC`, `MaterialProperty.MP_NORMAL`, `MaterialProperty.MP_OPACITY_MASK`, `MaterialProperty.MP_ROUGHNESS`, `MaterialSamplerType`, `MaterialSamplerType.SAMPLERTYPE_COLOR`, `MaterialSamplerType.SAMPLERTYPE_MASKS`, `MaterialSamplerType.SAMPLERTYPE_NORMAL`, `MaterialShadingModel`, `MaterialShadingModel.MSM_UNLIT`, `Paths`, `Paths.project_saved_dir`, `PlayerStart`, `Rotator`, `SingleAnimationPlayData`, `SkeletalMaterial`, `SkeletalMeshComponent`, `SkyAtmosphere`, `SkyLight`, `StaticMeshActor`, `SystemLibrary`, `SystemLibrary.execute_console_command`, `SystemLibrary.get_engine_version`, `TextRenderActor`, `TextureCompressionSettings`, `TextureCompressionSettings.TC_MASKS`, `TextureCompressionSettings.TC_NORMALMAP`, `Vector`, `get_default_object`, `get_editor_subsystem`, `log`, `log_error`

## Unverified editor-property names used
`animation_data`, `animation_mode`, `blend_mode`, `compression_settings`, `create_physics_asset`, `enable_root_motion`, `flip_green_channel`, `import_animations`, `import_as_skeletal`, `import_materials`, `import_mesh`, `import_mesh_lo_ds`, `import_morph_targets`, `import_textures`, `materials`, `max_texture_size`, `mesh`, `mesh_type_to_import`, `mobility`, `original_import_type`, `parameter_name`, `parent`, `parent_class`, `physics_asset`, `relative_location`, `relative_rotation`, `sampler_type`, `shading_model`, `skeletal_mesh_asset`, `skeleton`, `srgb`, `texture`, `two_sided`, `update_skeleton_reference_pose`, `world_size`

Because nothing here has been executed in Unreal, expect that a few names or enum values need a small fix in 5.9. The script records every failure with its traceback in Saved/NPCPack_ImportReport.json so the fix is quick.