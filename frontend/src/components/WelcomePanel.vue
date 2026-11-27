<script setup lang="ts">
import DemoBadge from '@/components/DemoBadge.vue'

const badges = ['备考目标：CET-6', '已连续学习 6 天']
</script>

<template>
  <section
    class="relative overflow-hidden rounded-panel border border-line bg-surface shadow-card"
  >
    <!-- 装饰图形：浅绿几何，不使用夸张插画 -->
    <svg
      class="pointer-events-none absolute top-0 right-0 hidden h-full w-[38%] sm:block"
      viewBox="0 0 340 170"
      fill="none"
      aria-hidden="true"
      preserveAspectRatio="xMidYMid slice"
    >
      <circle cx="266" cy="26" r="62" fill="#EAF4ED" />
      <circle cx="206" cy="132" r="42" fill="#F3F8F4" />
      <circle cx="300" cy="118" r="20" fill="#D5E3D8" opacity="0.75" />
      <circle cx="176" cy="44" r="7" fill="#B9D2C2" opacity="0.8" />
      <path
        d="M168 152c34-44 82-50 148-36"
        stroke="#B9D2C2"
        stroke-width="2"
        stroke-linecap="round"
        opacity="0.65"
      />
    </svg>

    <div class="relative z-10 px-5 py-6 sm:px-8 sm:py-7 lg:max-w-[64%]">
      <p class="m-0 text-caption font-medium text-primary">学习概览</p>

      <h2
        class="mt-2 mb-0 text-[22px] leading-snug font-semibold text-title sm:text-display"
      >
        欢迎来到译练 CET
      </h2>

      <p class="mt-2 mb-0 text-body text-muted">
        每天积累一点，让英语翻译更进一步。
      </p>

      <div class="mt-4 flex flex-wrap items-center gap-2">
        <span
          v-for="badge in badges"
          :key="badge"
          class="rounded-pill border border-line bg-brand-50 px-2.5 py-1 text-[11px] leading-none text-muted"
        >
          {{ badge }}
        </span>
        <DemoBadge />
      </div>
    </div>
  </section>
</template>
