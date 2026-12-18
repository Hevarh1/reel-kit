"""Brand-independent direction handoff. Creative decisions belong to the assistant."""

def packet(brief,language):
    return {
        'guide':'BRAND-DIRECTION.md',
        'brief':brief,
        'language':language,
        'principle':'Author subject-specific source from the actual brief; reference films teach construction, not replacement artwork.',
        'plan_file':'brand-plan.json',
        'decisions':[
            'Preserve supplied brand name, logo, colors, copy, assets and explicit constraints.',
            'Choose the product or service evidence and the change the audience should understand.',
            'Design a subject-specific transformation: starting state, action, meaningful intermediate shapes and resolved result.',
            'Choose style, materials, lighting, camera, copy, pacing and sound for this brand.',
            'Use original concept artwork when assets are absent; record reconstructions and avoid inventing product facts.',
            'Prove internal action with the camera locked, then review the hardest cinematic handoff and complete encoded film.'
        ],
        'render_paths':{
            'physical':'Model actual volume when a rotating camera exposes surfaces; use MorphSurface for changing geometry.',
            'digital':'Show genuine task/state consequences through live UI or data scenes; identify conceptual reconstructions.',
            'graphic':'Use shaped type, paths, ink or procedural illustration when they serve the subject better than 3D.',
            'footage':'Use supplied or properly sourced footage/assets when the actual product or people must be shown.'
        },
        'reference_use':'Reuse stable clocks, moving subjects, measured handoffs and review. Choose new objects and art; do not inherit the coffee cup, palette, copy, duration or composition.',
        'limit':'The connected assistant authors and reviews the film; this packet is not an embedded model or a guarantee of every possible brand result.'
    }

def draft(brief,language):
    return {
        'version':1,'status':'needs_original_direction','brief':brief,'language':language,
        'brand':{'name':None,'assets':[],'palette':[],'must_keep':[]},
        'promise':None,
        'subject':{'starting_state':None,'action':None,'intermediate_states':[],'resolved_result':None},
        'render_path':None,'shots':[],
        'review':{'hardest_handoff':None,'locked_camera_subject_region':None,'visual_status':'pending','sound_status':'pending'},
        'notes':'Assistant fills this from the brief before authoring; the user does not have to supply technical fields.'
    }
