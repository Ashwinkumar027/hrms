<template>
	<div
		v-if="visible && policies.length"
		class="fixed inset-0 z-[9999] flex items-center justify-center bg-black/50 backdrop-blur-[2px] p-4"
		@click.self="!isMandatory && closeModal()"
	>
		<div class="w-[90%] max-w-[330px] rounded-2xl bg-white shadow-2xl border border-gray-100 overflow-hidden flex flex-col max-h-[75vh]">
			<!-- Compact Header -->
			<div class="flex items-center justify-between px-3.5 py-2.5 border-b border-gray-100 bg-gradient-to-r from-blue-50/80 to-white">
				<div class="flex items-center gap-2">
					<span class="inline-flex items-center justify-center w-6 h-6 rounded-lg bg-blue-100 text-blue-600">
						<FeatherIcon name="file-text" class="w-3.5 h-3.5" />
					</span>
					<h3 class="text-[13px] font-bold text-gray-900 tracking-tight">
						{{ __("HR Policy Update") }}
						<span v-if="policies.length > 1" class="ml-1 inline-flex items-center px-1.5 py-0.5 rounded-full text-[10px] font-semibold bg-blue-100 text-blue-700">
							{{ policies.length }}
						</span>
					</h3>
				</div>
				<span
					v-if="isMandatory"
					class="inline-flex items-center px-2 py-0.5 rounded-full text-[10px] font-semibold bg-red-50 text-red-600 border border-red-200"
				>
					{{ __("Required") }}
				</span>
				<button
					v-else
					type="button"
					class="p-1 rounded-full text-gray-400 hover:text-gray-700 hover:bg-gray-100 transition"
					:aria-label="__('Close')"
					@click="closeModal"
				>
					<FeatherIcon name="x" class="w-3.5 h-3.5" />
				</button>
			</div>

			<!-- Compact Body -->
			<div class="p-3 overflow-y-auto flex flex-col gap-2.5">
				<div
					v-for="policy in policies"
					:key="policy.name"
					class="rounded-xl border border-gray-100 bg-slate-50/80 p-3 flex flex-col gap-2"
				>
					<div class="text-[13px] font-semibold text-gray-900 leading-snug">
						{{ policy.title || policy.policy_name }}
					</div>
					<div
						v-if="policy.description"
						class="text-[11.5px] text-gray-600 leading-relaxed prose prose-xs max-w-none [&_p]:m-0"
						v-html="policy.description"
					/>
					<div v-else class="text-[11.5px] text-gray-600 leading-relaxed">
						{{ __("Please review and acknowledge this HR policy.") }}
					</div>
					<a
						:href="policy.deep_link"
						class="mt-0.5 inline-flex items-center justify-center gap-1.5 w-full rounded-lg bg-blue-600 px-3 py-2 text-[12px] font-semibold text-white shadow-sm hover:bg-blue-700 active:scale-[0.99] transition no-underline"
					>
						<span>{{ policy.button_label || __("Read & Acknowledge Policy") }}</span>
						<FeatherIcon name="arrow-right" class="w-3.5 h-3.5" />
					</a>
				</div>
			</div>

			<!-- Slim Footer -->
			<div v-if="!isMandatory" class="px-3 pb-2.5 pt-1 bg-white">
				<button
					type="button"
					class="w-full rounded-lg py-1.5 text-[11.5px] font-medium text-gray-500 hover:text-gray-800 hover:bg-gray-100 transition"
					@click="closeModal"
				>
					{{ __("Close") }}
				</button>
			</div>
			<div v-else class="px-3 pb-2.5 pt-1 bg-white text-center">
				<span class="text-[11px] font-medium text-gray-500">
					{{ __("Please read & acknowledge to continue") }}
				</span>
			</div>
		</div>
	</div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, inject } from "vue"
import { call, FeatherIcon } from "frappe-ui"

const __ = inject("$translate")
const visible = ref(false)
const policies = ref([])

const isMandatory = computed(() =>
	policies.value.some((p) => Boolean(p.require_acknowledgement_to_close))
)

const closeModal = () => {
	if (isMandatory.value) return
	visible.value = false
}

const fetchPendingPolicies = async () => {
	try {
		const res = await call("hrms.hrms_custom.api.policy.get_pending_popup_policies", {
			surface: "pwa",
		})
		if (Array.isArray(res) && res.length > 0) {
			policies.value = res
			visible.value = true
		} else {
			policies.value = []
			visible.value = false
		}
	} catch (e) {
		// Strictly fail-open: never interfere with Check-In / Check-Out
		visible.value = false
	}
}

const handlePageShow = (event) => {
	if (event && event.persisted) {
		fetchPendingPolicies()
	}
}

const handleVisibilityChange = () => {
	if (document.visibilityState === "visible" && visible.value) {
		fetchPendingPolicies()
	}
}

onMounted(() => {
	fetchPendingPolicies()
	window.addEventListener("pageshow", handlePageShow)
	document.addEventListener("visibilitychange", handleVisibilityChange)
})

onUnmounted(() => {
	window.removeEventListener("pageshow", handlePageShow)
	document.removeEventListener("visibilitychange", handleVisibilityChange)
})

defineExpose({ fetchPendingPolicies })
</script>
