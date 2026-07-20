<script setup lang="ts">
import { onLaunch } from '@dcloudio/uni-app'
import { ensureLogin } from './utils/auth'

onLaunch(async () => {
  try {
    await ensureLogin()
  } catch (e) {
    console.error('bootstrap failed', e)
  }
})
</script>

<style>
page {
  background: #eef2ef;
  color: #1d2b26;
  font-family: "PingFang SC", "Noto Sans SC", "Source Han Sans SC", "Segoe UI", sans-serif;
  font-size: 28rpx;
}

.page {
  min-height: 100vh;
  padding: 24rpx 28rpx 56rpx;
  box-sizing: border-box;
  background:
    radial-gradient(900rpx 520rpx at 0% -10%, rgba(61, 127, 106, 0.18) 0%, transparent 55%),
    radial-gradient(800rpx 480rpx at 100% 0%, rgba(120, 148, 168, 0.16) 0%, transparent 50%),
    #eef2ef;
}

.section-title {
  font-size: 26rpx;
  color: #5d6a62;
  margin: 8rpx 0 16rpx;
  font-weight: 600;
}

.gap-banner {
  background: linear-gradient(145deg, #1f4d45, #2a6b5c);
  color: #f7fff9;
  border-radius: 24rpx;
  padding: 22rpx 24rpx;
  margin-bottom: 20rpx;
}

.gap-banner.done {
  background: linear-gradient(145deg, #24543a, #3a7a52);
}

.habit-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 22rpx 8rpx;
  border-bottom: 1rpx solid rgba(31, 77, 69, 0.1);
}

.habit-name {
  font-size: 30rpx;
  font-weight: 600;
}

.habit-meta {
  font-size: 22rpx;
  color: #6b7468;
  margin-top: 6rpx;
}

.btn {
  min-width: 140rpx;
  height: 68rpx;
  line-height: 68rpx;
  padding: 0 24rpx;
  border-radius: 16rpx;
  background: #1f4d45;
  color: #fff;
  font-size: 26rpx;
  text-align: center;
}

.btn.ghost {
  background: transparent;
  color: #1f4d45;
  border: 1rpx solid rgba(31, 77, 69, 0.35);
}

.btn.done,
.btn.soft {
  background: #d9e5e0;
  color: #355850;
}

.btn.small {
  min-width: 96rpx;
  height: 56rpx;
  line-height: 56rpx;
  font-size: 24rpx;
}

.companion-scroll {
  white-space: nowrap;
  margin-bottom: 12rpx;
}

.companion-chip {
  display: inline-flex;
  flex-direction: column;
  width: 180rpx;
  margin-right: 16rpx;
  padding: 16rpx;
  border-radius: 16rpx;
  background: rgba(255, 255, 255, 0.75);
}

.input {
  background: rgba(255, 255, 255, 0.9);
  border: 1rpx solid rgba(31, 77, 69, 0.14);
  border-radius: 14rpx;
  padding: 16rpx 20rpx;
  margin-bottom: 16rpx;
}

.card-plain {
  padding: 8rpx 0 24rpx;
}

.muted {
  color: #6b7468;
  font-size: 24rpx;
}
</style>
