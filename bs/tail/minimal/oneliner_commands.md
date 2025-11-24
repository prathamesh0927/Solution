# Simple One-Liner Log Generators for Interview

## 1. **Simplest - Just counter** ⭐
```bash
while true; do echo "Log $((i++))" >> test.log; sleep 1; done
```

## 2. **With timestamp** (Easy to remember)
```bash
while true; do echo "$(date): Log entry" >> test.log; sleep 1; done
```

## 3. **Compact with sequence**
```bash
for i in {1..100}; do echo "Entry $i" >> test.log; sleep 0.5; done
```

## 4. **Using seq (infinite)**
```bash
seq 1 inf | while read i; do echo "Log $i" >> test.log; sleep 1; done
```

## 5. **Super minimal** 🔥
```bash
while :; do echo $RANDOM >> test.log; sleep 1; done
```

## 6. **With visible output** (shows what's being written)
```bash
while true; do echo "Log $(date +%s)" | tee -a test.log; sleep 1; done
```

## Initial setup (create file with 10 lines):
```bash
seq 1 10 | sed 's/^/Initial log /' > test.log
```

## Pro tip for interview:
Use the simplest one (#1 or #5) - easy to type, hard to mess up, shows you know bash!

## Stop any of these with: `Ctrl+C`
