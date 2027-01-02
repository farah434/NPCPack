# Steps that need your PC (PowerShell 5.1)
Run each block in order. Edit the first two paths.

## 1. Reimport all seven meshes on a fresh copy
The branch holds the final FBX files but still the old `.uasset` meshes, so reimport all seven. (Your earlier test used the first versions of PoliceOfficer, Mechanic and DeliveryWorker.)
```powershell
$Repo = 'C:\NPCPack_repo'          # your clone, on branch c2-marketplace
$Test = 'C:\NPCPack_final_test'
robocopy "$Repo\NPCPack_UE59_Kit" $Test /E /NFL /NDL /NJH /NP
$UE = 'C:\Users\user\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe'
Start-Process -FilePath $UE -ArgumentList "`"$Test\NPCPack.uproject`""
```
In Unreal, Output Log "Cmd" box:
```
py "C:/NPCPack_final_test/Scripts/reimport_c2_meshes.py"
```
## 2. Look at it
Open L_Showcase and L_AnimationGallery (upright, facing the camera), play all clips, force LOD 0-3. Check radio, pouches, backpack, hats, aprons. Then File > Exit.

## 3. Copy the seven meshes back and commit
```powershell
foreach ($n in 'PoliceOfficer','SecurityGuard','ConstructionWorker','Mechanic','DeliveryWorker','Shopkeeper','StreetVendor') {
  Copy-Item "$Test\Content\NPCPack\Characters\$n\SK_$n.uasset" "$Repo\NPCPack_UE59_Kit\Content\NPCPack\Characters\$n\" -Force
}
cd $Repo
python NPCPack_UE59_Kit\Tools\make_checksums.py
git add NPCPack_UE59_Kit/Content/NPCPack/Characters NPCPack_UE59_Kit/SHA256SUMS.txt
git commit -m "C2: reimported seven skeletal meshes in UE 5.9"
git push origin c2-marketplace
```
## 4. Build the Fab zip (after the blockers are closed)
```powershell
python NPCPack_UE59_Kit\Tools\make_fab_zip.py NPCPack_UE59_Kit C:\NPCPack_Fab.zip
```
Python 3 is needed for steps 3 and 4 (`python --version`).
