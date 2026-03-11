# Apply Null + Camera setup and rotation animation (from log4 workflow, without reset/delete).
# Zasada: tylko skrypt Python, nie używamy MCP tools.
# Run in Cinema 4D: Script Manager -> Run Script, or Execute Python script in MCP.
# Assumes a fresh scene (no need to delete existing objects).

import c4d

def main():
    doc = c4d.documents.GetActiveDocument()
    if not doc:
        raise RuntimeError("No active document")

    fps = doc.GetFps()
    doc.StartUndo()

    # 1. Create Null
    null = c4d.BaseObject(c4d.Onull)
    if not null:
        doc.EndUndo()
        raise RuntimeError("Failed to create Null")
    null.SetName("Null")
    doc.InsertObject(null, None, None)
    doc.AddUndo(c4d.UNDOTYPE_NEW, null)

    # 2. Create Camera
    camera = c4d.BaseObject(c4d.Ocamera)
    if not camera:
        doc.EndUndo()
        raise RuntimeError("Failed to create Camera")
    camera.SetName("Camera")
    doc.InsertObject(camera)
    doc.AddUndo(c4d.UNDOTYPE_NEW, camera)

    # 3. Reparent: Camera under Null
    camera.Remove()
    camera.InsertUnder(null)
    doc.AddUndo(c4d.UNDOTYPE_CHANGE, camera)

    # 4. Keyframe rotation on Null: frame 0 = 0°, frame 90 = 360° around X
    def set_rotation_keyframe(obj, frame, rotation_deg):
        """Set rotation keyframe; rotation_deg = [h, p, b] in degrees."""
        if not obj or not isinstance(rotation_deg, (list, tuple)) or len(rotation_deg) < 3:
            return False
        try:
            rot_rad = c4d.Vector(
                c4d.utils.DegToRad(rotation_deg[0]),
                c4d.utils.DegToRad(rotation_deg[1]),
                c4d.utils.DegToRad(rotation_deg[2]),
            )
            obj.SetRotation(rot_rad)
            prop_id = getattr(
                c4d, "ID_BASEOBJECT_REL_ROTATION", c4d.ID_BASEOBJECT_ROTATION
            )
            component_ids = [c4d.VECTOR_X, c4d.VECTOR_Y, c4d.VECTOR_Z]
            time = c4d.BaseTime(frame, fps)
            for i, comp_id in enumerate(component_ids):
                track = obj.FindCTrack(
                    c4d.DescID(
                        c4d.DescLevel(prop_id, c4d.DTYPE_VECTOR, 0),
                        c4d.DescLevel(comp_id, c4d.DTYPE_REAL, 0),
                    )
                )
                if track is None:
                    track = c4d.CTrack(
                        obj,
                        c4d.DescID(
                            c4d.DescLevel(prop_id, c4d.DTYPE_VECTOR, 0),
                            c4d.DescLevel(comp_id, c4d.DTYPE_REAL, 0),
                        ),
                    )
                    obj.InsertTrackSorted(track)
                curve = track.GetCurve()
                key = curve.AddKey(time)
                if key and key["key"]:
                    key["key"].SetValue(curve, c4d.utils.DegToRad(rotation_deg[i]))
                    nidx = key["nidx"]
                    if doc:
                        curve.SetKeyDefault(doc, nidx)
            return True
        except Exception as e:
            print("Keyframe error:", e)
            return False

    set_rotation_keyframe(null, 0, [0.0, 0.0, 0.0])
    set_rotation_keyframe(null, 90, [360.0, 0.0, 0.0])

    doc.EndUndo()
    c4d.EventAdd()
    print("Done: Null + Camera (parented), rotation keyframes at 0 and 90.")


if __name__ == "__main__":
    main()
