import asyncio
from playwright.async_api import async_playwright, TimeoutError

async def worker_mvp(prompt_text: str):
    async with async_playwright() as p:
        # 1. 状态固化：启动持久化上下文 (类似打开你平时的 Chrome)
        # 第一次运行会生成 browser_data 文件夹，你需要手动扫码登录。
        # 第二次运行它就会记住你的登录状态。
        user_data_dir = "./browser_data"
        browser = await p.chromium.launch_persistent_context( #状态固化
            user_data_dir,
            headless=False, # 调试阶段必须设为 False，让你看到界面
            args=["--start-maximized"], # 默认最大化窗口，减少响应式布局带来的干扰
            no_viewport=True
        )

        page = await browser.new_page()
        target_url = "https://kimi.moonshot.cn/"
        print(f"[*] 牛马 01 号出动，目标：{target_url}")
        await page.goto(target_url)

        print("[*] 准备配置 AI 大脑，尝试打开模型菜单...")
            
        # 1. 第一步：精准点击你刚刚抓到的触发器，展开菜单
        menu_trigger = page.locator('.current-model').first
        await menu_trigger.click()
            
        # 给前端 0.5 秒的菜单下拉动画时间
        await page.wait_for_timeout(500) 
            
        print("[*] 菜单已展开，正在锁定 'K2.6 思考' 模型...")
        # 2. 第二步：在展开的菜单中点击目标模型
        think_model_btn = page.locator('.model-item').filter(has_text="K2.6 思考").first
            
        # 因为菜单已经展开，所以这里绝对 visible，不会再超时了
        await think_model_btn.wait_for(state="visible", timeout=5000)
        await think_model_btn.click()
            
        print("[+] 模型切换完毕！当前已挂载 'K2.6 思考' 大脑。")
        await page.wait_for_timeout(500)

        # 2. 容错循环 & DOM 定位
        try:
            print("[*] 尝试获取页面输入框的控制权...")
            
            # 【嗅觉培养点】：这是 Kimi 输入框的 CSS 属性之一。
            # 实战中你需要按 F12 (开发者工具)，用小箭头去戳那个输入框，找到最独一无二的属性。
            chat_box = page.locator('div[contenteditable="true"]').first#测试expectation失败，改成true_test了，等正式环境再改回true
            
            # 给它 5 秒钟时间加载，如果网络卡了或者被反爬弹窗挡住，就会超时报错
            await chat_box.wait_for(timeout=5000)
            
            print(f"[+] 锁定输入框！准备注入任务.{prompt_text[:10]}")
            await chat_box.fill(prompt_text)
            
            # 模拟人的停顿，防止被风控 (Jitter)
            await page.wait_for_timeout(1500)
            
            print("[*] 任务注入完毕，等待回传...")
            #send_btn = page.locator('button[aria-label="发送"]').first   #这个方法不好，直接使用回车
            #await send_btn.click()
            await chat_box.press("Enter")
            #await page.pause() 

            # --- 终极战术：心跳侦测法---
            print("[*] 启动心跳侦测法，死盯文本流...") 

            reply_content = page.locator('.markdown').last

            last_length = 0
            unchanged_ticks = 0
            
            # 给 Kimi 一分钟的反应时间，等第一句话吐出来
            await page.wait_for_timeout(60000) 
            
            # 最大循环 180 次，也就是最多等 15 分钟，防止它一直写个不停（虽然不太可能）
            for _ in range(180):
                await page.wait_for_timeout(5000) # 每5秒钟去DOM里看一眼
                
                # 直接拔出当前所有的纯文本
                current_text = await reply_content.inner_text()
                current_length = len(current_text)
                
                # 核心逻辑：如果有字，而且字数跟上一秒完全一样，说明它停了
                if current_length > 0 and current_length == last_length:
                    unchanged_ticks += 1
                else:
                    # 如果字数变了，说明心脏还在跳，计数器清零，更新比对样本
                    unchanged_ticks = 0
                    last_length = current_length
                    
                # 如果连续 3 秒字数都没变，判定它彻底写完了！
                if unchanged_ticks >= 3:
                    print("[+] 心跳停止 3 秒，AI 输出彻底完毕！")
                    break

            # 2. 最终载荷提取
            final_text = await reply_content.inner_text()

            # 3. 完美打印
            print("\n================ 截获的 AI 回答 ================")
            print(final_text)
            print("==================================================\n")

        except Exception as e:
            # 捕获所有可能的报错（超时、网断、DOM找不到等）
            print(f"\n[!!!] 致命异常：自动化流程中断！")
            print(f"[!!!] 错误详情: {e}")
            
            # 直接抛出异常，让脚本原形毕露地崩溃并打印 traceback 堆栈
            # 这样你就能在控制台一眼看出到底是哪一行代码、出了什么错，后面的事后面再说
            raise

        '''except TimeoutError:
            # 3. 赛博包工头的绝招：人工接管模式
            print("\n[!] 警告：DOM 元素定位失败，可能是网站改版、要求滑块验证或网络卡顿！")
            print("[!] 触发熔断机制，进入人工接管...")
            print("[!] 请在弹出的浏览器中手动完成操作，然后在 Playwright Inspector 面板点击 'Resume' 继续代码！")
            
            # 代码会在这里死等，直到你人工确认没问题了，点击 Resume。
            await page.pause() 
            
            print("[+] 人工介入结束，系统重新接管，继续执行剩余逻辑...")

            await page.keyboard.insert_text("你好，请给我讲一个关于白雪公主的冷笑话和其历史依据")
            
            # 模拟人的停顿，防止被风控 (Jitter)
            await page.wait_for_timeout(1500)
            
            print("[*] 任务注入完毕，等待回传 (测试阶段，暂不点击发送)...")
            #send_btn = page.locator('button[aria-label="发送"]').first
            #await send_btn.click()'''

        print("[*] 单机闭环测试结束，准备清理战场。")
        # 保持窗口开启几秒让你看清楚结果
        await page.wait_for_timeout(3000)
        await browser.close()

if __name__ == "__main__":
    test_prompt = "你好，请给我讲讲人类的历史"
    result = asyncio.run(worker_mvp(test_prompt))
    print("API 测试返回结果:", result)