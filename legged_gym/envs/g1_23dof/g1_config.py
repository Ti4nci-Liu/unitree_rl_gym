from legged_gym.envs.base.legged_robot_config import LeggedRobotCfg, LeggedRobotCfgPPO

class G1_23DOF_Cfg( LeggedRobotCfg ):
    class init_state( LeggedRobotCfg.init_state ):
        pos = [0.0, 0.0, 0.8] # x,y,z [m]
        default_joint_angles = { # = target angles [rad] when action = 0.0
            # 6 joints on left leg
            'left_hip_yaw_joint' : 0. ,   
            'left_hip_roll_joint' : 0,               
            'left_hip_pitch_joint' : -0.1,         
            'left_knee_joint' : 0.3,       
            'left_ankle_pitch_joint' : -0.2,     
            'left_ankle_roll_joint' : 0,     
            # 6 joints on right leg
            'right_hip_yaw_joint' : 0., 
            'right_hip_roll_joint' : 0, 
            'right_hip_pitch_joint' : -0.1,                                       
            'right_knee_joint' : 0.3,                                             
            'right_ankle_pitch_joint': -0.2,                              
            'right_ankle_roll_joint' : 0,       
            # waist
            'waist_yaw_joint': 0.0,
            # 5 joints on the left arm
            'left_shoulder_pitch_joint': 0.0,
            'left_shoulder_roll_joint': 0.2,
            'left_shoulder_yaw_joint': 0.0,
            'left_elbow_joint': 1.0,
            'left_wrist_roll_joint': 0.0,
            # 5 joints on the right arm
            'right_shoulder_pitch_joint': 0.0,
            'right_shoulder_roll_joint': 0.2,
            'right_shoulder_yaw_joint': 0.0,
            'right_elbow_joint': 1.0,
            'right_wrist_roll_joint': 0.0
        } # in total 23 dof
    
    class env(LeggedRobotCfg.env):
        # num_observations = 47 # 3 + 3 + 3 + 12 + 12 + 12 + 1 + 1
        # num_privileged_obs = 50 # add extra root velocity
        num_observations = 78 # 3 + 3 + 3 + 23 + 23 + 23 + 1 + 1
        num_privileged_obs = 81 # add extra root velocity
        num_actions = 23

    class domain_rand(LeggedRobotCfg.domain_rand):
        randomize_friction = True
        friction_range = [0.1, 1.25]
        randomize_base_mass = True
        added_mass_range = [-1., 3.]
        push_robots = True
        push_interval_s = 5
        max_push_vel_xy = 1.5

    class control( LeggedRobotCfg.control ):
        # PD Drive parameters:
        control_type = 'P'
        # PD Drive parameters:
        stiffness = {   'hip_yaw': 100,
                        'hip_roll': 100,
                        'hip_pitch': 100,
                        'knee': 150,
                        'ankle': 40,
                        'waist_yaw': 400,
                        'shoulder_pitch': 90,
                        'shoulder_roll': 60,
                        'shoulder_yaw': 20,
                        'elbow': 60,
                        'wrist_roll': 4,
                    }  # [N*m/rad]
        damping = {     'hip_yaw': 2,
                        'hip_roll': 2,
                        'hip_pitch': 2,
                        'knee': 4,
                        'ankle': 2,
                        'waist_yaw': 5,
                        'shoulder_pitch': 2.0,
                        'shoulder_roll': 1.0,
                        'shoulder_yaw': 0.4,
                        'elbow': 1.0,
                        'wrist_roll': 0.2,
                    }  # [N*m/rad]  # [N*m*s/rad]
        # action scale: target angle = actionScale * action + defaultAngle
        action_scale = 0.25
        # decimation: Number of control action updates @ sim DT per policy DT
        decimation = 4
    
    class commnads:
        curriculum = False
        max_curriculum = 1.
        num_commands = 4 # default: lin_vel_x, lin_vel_y, ang_vel_yaw, heading (in heading mode ang_vel_yaw is recomputed from heading error)
        resampling_time = 50. # time before command are changed[s]
        heading_command = True # if true: compute ang vel command from heading error
        class ranges:
            lin_vel_x = [-0., 0.] # min max [m/s]
            lin_vel_y = [-0., 0.]   # min max [m/s]
            ang_vel_yaw = [-0, 0]    # min max [rad/s]
            heading = [-0, 0]

    class asset( LeggedRobotCfg.asset ):
        file = '{LEGGED_GYM_ROOT_DIR}/resources/robots/g1_description/g1_23dof.urdf'
        name = "g1_23dof"
        foot_name = "ankle_roll"
        penalize_contacts_on = ["hip", "knee"]
        terminate_after_contacts_on = ["pelvis"]
        self_collisions = 0 # 1 to disable, 0 to enable...bitwise filter
        flip_visual_attachments = False

    class rewards( LeggedRobotCfg.rewards ):

        soft_dof_pos_limit = 0.9
        base_height_target = 0.78
        
        class scales( LeggedRobotCfg.rewards.scales ):
            tracking_lin_vel = 0.1
            tracking_ang_vel = 0.1
            lin_vel_z = -2.0
            ang_vel_xy = -5.0
            orientation = 0.0
            base_height = -10.0
            dof_acc = -2.5e-7
            dof_vel = -1e-3
            feet_air_time = 0.0
            collision = 0.0
            action_rate = 0.0
            stand_still = 10.0
            dof_pos_limits = -5.0
            alive = 1.0
            hip_pos = 0.0
            contact_no_vel = 0.0
            feet_swing_height = 0.0
            contact = 0.0

class G1_23DOF_PPO( LeggedRobotCfgPPO ):
    class policy:
        init_noise_std = 0.5
        actor_hidden_dims = [32]
        critic_hidden_dims = [32]
        activation = 'elu' # can be elu, relu, selu, crelu, lrelu, tanh, sigmoid
        # only for 'ActorCriticRecurrent':
        rnn_type = 'lstm'
        rnn_hidden_size = 64
        rnn_num_layers = 1
        
    class algorithm( LeggedRobotCfgPPO.algorithm ):
        entropy_coef = 0.01
    class runner( LeggedRobotCfgPPO.runner ):
        policy_class_name = "ActorCriticRecurrent"
        max_iterations = 10000
        run_name = ''
        experiment_name = 'g1_23dof'
