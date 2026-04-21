-- CoppeliaSim 4.x: add as threaded child script to a dummy model (cuboid + optional revolute joint).
-- Ensures a ZMQ remote API server is available on the default port (edit in simulation settings).

function sysCall_init()
    twin = sim.getObjectHandle('Twin')
    joint = -1
    local ok, h = pcall(function() return sim.getObjectHandle('TwinJoint') end)
    if ok then joint = h end
end

function sysCall_actuation()
    -- Optional: read custom data from signaling (set by remote client)
    local speed = 1.0
    local s = sim.getStringSignal('twin_speed')
    if s and #s > 0 then
        speed = tonumber(s) or 1.0
    end
    if joint ~= -1 then
        sim.setJointTargetVelocity(joint, 0.4 * speed)
    end
end
