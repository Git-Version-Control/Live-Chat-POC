🎭 Chat Expiry Scenario Test
============================================================
Scenario:
• Chat 1: Product 101 - Will expire naturally
• Chat 2: Product 101 - Will be extended by user
• Chat 3: Product 102 - Will expire naturally
============================================================
✅ Connected to server!
📤 Adding 3 scenario chats...
============================================================
📝 Adding Chat 1: scenario-expire-101-001
   Product: 101
   Expiry: 6 minutes
   Behavior: Will expire
📝 QUEUE ADDED: You have been added to the queue.

📝 Adding Chat 2: scenario-extend-101-002
   Product: 101
   Expiry: 6 minutes
   Behavior: Will extend
📝 QUEUE ADDED: You have been added to the queue.

📝 Adding Chat 3: scenario-expire-102-003
   Product: 102
   Expiry: 7 minutes
   Behavior: Will expire
📝 QUEUE ADDED: You have been added to the queue.

✅ All chats added!
🔍 Monitoring for expiry warnings...
⏰ Warnings expected:
   - scenario-expire-101-001: ~5 minutes
   - scenario-extend-101-002: ~5 minutes (will extend)
   - scenario-expire-102-003: ~5 minutes

⏳ Monitoring for 8 minutes...
⏰ Elapsed: 0m30s, Remaining: ~7m
⏰ Elapsed: 1m00s, Remaining: ~7m
⏰ Elapsed: 1m30s, Remaining: ~6m
⏰ Elapsed: 2m00s, Remaining: ~6m
⏰ Elapsed: 2m30s, Remaining: ~5m
⏰ Elapsed: 3m00s, Remaining: ~5m
👋 Disconnected

🛑 Test interrupted by user
(venv) PS C:\Users\chara\Desktop\Projects\live-chat-poc\backend> python .\tests\scenario_test.py
🎭 Chat Expiry Scenario Test
============================================================
Scenario:
• Chat 1: Product 101 - Will expire naturally
• Chat 2: Product 101 - Will be extended by user
• Chat 3: Product 102 - Will expire naturally
============================================================
✅ Connected to server!
📤 Adding 3 scenario chats...
============================================================
📝 Adding Chat 1: scenario-expire-101-001
   Product: 101
   Expiry: 6 minutes
   Behavior: Will expire
📝 QUEUE ADDED: You have been added to the queue.

📝 Adding Chat 2: scenario-extend-101-002
   Product: 101
   Expiry: 6 minutes
   Behavior: Will extend
📝 QUEUE ADDED: You have been added to the queue.

📝 Adding Chat 3: scenario-expire-102-003
   Product: 102
   Expiry: 7 minutes
   Behavior: Will expire
📝 QUEUE ADDED: You have been added to the queue.

✅ All chats added!
🔍 Monitoring for expiry warnings...
⏰ Warnings expected:
   - scenario-expire-101-001: ~5 minutes
   - scenario-extend-101-002: ~5 minutes (will extend)
   - scenario-expire-102-003: ~5 minutes

⏳ Monitoring for 8 minutes...
⏰ Elapsed: 0m30s, Remaining: ~7m
🚨 EXPIRY WARNING for scenario-expire-101-001: {'chat_id': 'scenario-expire-101-001', 'message': 'Your session will expire in 5 minutes. Do you want to extend or end the session?', 'expires_in_minutes': 5, 'can_extend': True}
⏹️ Letting scenario-expire-101-001 expire naturally
🚨 EXPIRY WARNING for scenario-extend-101-002: {'chat_id': 'scenario-extend-101-002', 'message': 'Your session will expire in 5 minutes. Do you want to extend or end the session?', 'expires_in_minutes': 5, 'can_extend': True}
🔄 Extending scenario-extend-101-002...
✅ SESSION EXTENDED: {'chat_id': 'scenario-extend-101-002', 'message': 'Session extended by 5 minutes', 'additional_minutes': 5}
⏰ Elapsed: 1m00s, Remaining: ~7m
⏰ Elapsed: 1m30s, Remaining: ~6m
🚨 EXPIRY WARNING for scenario-expire-102-003: {'chat_id': 'scenario-expire-102-003', 'message': 'Your session will expire in 5 minutes. Do you want to extend or end the session?', 'expires_in_minutes': 5, 'can_extend': True}
⏹️ Letting scenario-expire-102-003 expire naturally
⏰ Elapsed: 2m00s, Remaining: ~6m
⏰ Elapsed: 2m30s, Remaining: ~5m
⏰ Elapsed: 3m00s, Remaining: ~5m
⏰ Elapsed: 3m30s, Remaining: ~4m
⏰ Elapsed: 4m00s, Remaining: ~4m
⏰ Elapsed: 4m30s, Remaining: ~3m
⏰ Elapsed: 5m00s, Remaining: ~3m
⏰ Elapsed: 5m30s, Remaining: ~2m
🚨 EXPIRY WARNING for scenario-extend-101-002: {'chat_id': 'scenario-extend-101-002', 'message': 'Your session will expire in 5 minutes. Do you want to extend or end the session?', 'expires_in_minutes': 5, 'can_extend': True}
🔄 Extending scenario-extend-101-002...
✅ SESSION EXTENDED: {'chat_id': 'scenario-extend-101-002', 'message': 'Session extended by 5 minutes', 'additional_minutes': 5}
⏰ Elapsed: 6m00s, Remaining: ~2m
⏰ Elapsed: 6m30s, Remaining: ~1m
⏰ Elapsed: 7m00s, Remaining: ~1m
⏰ Elapsed: 7m30s, Remaining: ~0m
⏰ Elapsed: 8m00s, Remaining: ~0m
📊 Monitoring complete!
👋 Disconnected