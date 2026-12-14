#pragma once
#include "AEConfig.h"
#include "AE_Effect.h"
#include "GenericState.hpp"
namespace generic_effect {
bool Attach(const Selection* selection) noexcept;
PF_Err Forward(PF_Cmd, PF_InData*, PF_OutData*, PF_ParamDef*[], PF_LayerDef*, void*) noexcept;
}
