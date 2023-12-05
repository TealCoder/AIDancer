
# No matter what constraints I put on the camera, it breaks out of them and tracks what it wants.


# This keeps the camera at a constant distance 
# Track the character's crotch (invalidating all the above aiming)
if False:
    camera.lock_rotation[0] = True  # Lock X axis rotation
    camera.lock_rotation[2] = True  # Lock Z axis rotation
    camera.lock_location[0] = True  # Lock X axis location
    camera.lock_location[1] = True  # Lock Y axis location
    camera.lock_location[2] = True  # Lock Z axis location (if you want the camera to stay at a fixed height)

    # Create a Child Of constraint
    constraint = camera.constraints.new(type='CHILD_OF')

    # Set the target of the constraint to the armature and the subtarget to the bone
    constraint.target = armature
    constraint.subtarget = armature.pose.bones['m_avg_Pelvis'].name

    camera.lock_rotation[0] = True  # Lock X axis rotation
    camera.lock_rotation[2] = True  # Lock Z axis rotation
    camera.lock_location[0] = True  # Lock X axis location
    camera.lock_location[1] = True  # Lock Y axis location
    camera.lock_location[2] = True  # Lock Z axis location (if you want the camera to stay at a fixed height)
    
if False:
    camera.lock_rotation[0] = True  # Lock X axis
    camera.lock_rotation[2] = True  # Lock Z axis

    # Create a Track To constraint
    constraint = camera.constraints.new(type='TRACK_TO')

    # Set the target of the constraint
    constraint.target = armature

    # Adjust constraint settings
    constraint.track_axis = 'TRACK_NEGATIVE_Z'
    constraint.up_axis = 'UP_Y'

    camera.lock_rotation[0] = True  # Lock X axis rotation
    camera.lock_rotation[2] = True  # Lock Z axis rotation
    camera.lock_location[0] = True  # Lock X axis location
    camera.lock_location[1] = True  # Lock Y axis location
    camera.lock_location[2] = True  # Lock Z axis location (if you want the camera to stay at a fixed height)

