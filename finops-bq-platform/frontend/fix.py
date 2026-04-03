html = open('index.html').read()

# Find the loadSessions URL and fix it
import re
fixed = re.sub(
    r"var url = API \+ '/sessions/\?[^']*';",
    "var url = API + '/sessions/?hours=' + hours + '&min_duration=' + dur + '&page_size=200';",
    html
)

# Also fix fetch url if it uses template literal
fixed = re.sub(
    r"let url = `[^`]+sessions[^`]+`;",
    "var url = API + '/sessions/?hours=0&min_duration=0&page_size=200';",
    fixed
)

open('index.html', 'w').write(fixed)
print('Done')

# Show the url line
for i, line in enumerate(fixed.split('\n')):
    if 'var url' in line or 'let url' in line:
        print('Line', i+1, ':', line.strip())
