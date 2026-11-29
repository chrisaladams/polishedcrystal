; Reward points (owner decision, 2026-11-29: rewards, additional Pokemon, capture conditions and balance are NOT final; a dedicated whole-game
; Rewards, Progression and Pacing Review follows the story, adventure and audiovisual passes: docs/rewards-hooks.md).
;
; Every adventure that ends in a place a reward could be given calls `reward_point REWARD_*` there. RewardPointFar is where the review will hang
; the decisions (an item, a Pokemon opportunity, a cosmetic, an environmental change), one place for all of them, so no adventure's script needs
; editing then. Today it does nothing.

RewardPointFar:
; hScriptVar = the reward point (REWARD_*)
	end
