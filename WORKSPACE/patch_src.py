"""Local fix-ups applied to the cloned repos in src/ by `pixi run setup`.

Each patch is idempotent and skips quietly once upstream has fixed the file, so
it is safe to re-run after `pixi run update`. Delete a patch here once its
upstream fix has landed.
"""
import pathlib
import sys

SRC = pathlib.Path(__file__).resolve().parent / "src"


def patch(rel_path, old, new, why):
    # Idempotent as long as `new` does not contain `old`.
    assert old not in new
    path = SRC / rel_path
    if not path.is_file():
        print(f"patch_src: {rel_path} not found, skipping")
        return
    text = path.read_text()
    if old not in text:
        return
    path.write_text(text.replace(old, new))
    print(f"patch_src: {rel_path}: {why}")


# RoboStack has no trac_ik build for Windows; KDL ships with MoveIt everywhere.
if sys.platform == "win32":
    patch(
        "icclab_summit_xl/icclab_summit_xl_move_it_config/config/kinematics.yaml",
        "trac_ik_kinematics_plugin/TRAC_IKKinematicsPlugin",
        "kdl_kinematics_plugin/KDLKinematicsPlugin",
        "arm IK switched from trac_ik to KDL (no trac_ik on Windows)",
    )


# Not needed on any platform and not buildable without the vendor driver stack:
# only the gripper's description package is used. (A Python step, not `touch` in
# the pixi task, so that it also runs in pixi's cross-platform shell on Windows.)
for pkg in ("robotiq_driver", "robotiq_controllers", "robotiq_hardware_tests"):
    ignore = SRC / "ros2_robotiq_gripper" / pkg / "COLCON_IGNORE"
    if ignore.parent.is_dir() and not ignore.exists():
        ignore.touch()
        print(f"patch_src: ros2_robotiq_gripper/{pkg}: COLCON_IGNORE added")
