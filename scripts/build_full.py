"""Build reviewed CSV and offline dashboard input. See report/full-method.md."""
from pathlib import Path
from collections import Counter
import csv,json,re,unicodedata,sys

def read(path):
    with open(path,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(path,rows):
    with open(path,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def normal(s):
    return re.sub(r'[\u2010-\u2015−-]+',' ',unicodedata.normalize('NFKC',s)).lower()
# Named topics are non-exclusive. Each expression counts once per title.
terms={
'LLM':r'\b(?:m?llms?|large (?:multimodal |multi modal )?language models?)\b',
'Agent':r'\bagent(?:s|ic)?\b','MCP':r'\bmcp\b|model context protocol',
'RAG':r'\b(?:graph)?rag\b|retrieval augmented','Prompt injection':r'prompt injections?',
'Jailbreak':r'jailbreak','多模态':r'multi ?modal|\bmllms?\b|vision language',
'扩散模型':r'\bdiffusion (?:based |generative )?models?\b|\bstable diffusion\b',
'水印':r'watermark','机器遗忘':r'unlearn','成员推断':r'membership inference','后门':r'backdoor',
'联邦学习':r'federated (?:graph |machine |deep )?learning','模型溯源':r'model (?:lineage|provenance)|provenance of .*models?',
'供应链':r'supply chains?|\bsboms?\b|software bill of materials','SBOM':r'\bsboms?\b|software bill of materials',
'开源':r'open source|\boss\b','Fuzzing':r'fuzz','Rust':r'\brust\b','Linux':r'\blinux\b','内核':r'kernel','内存安全':r'memory (?:safety|corruption|safe)|use after free',
'TEE':r'\b(?:tees?|sgx|sev|tdx|trustzone|enclaves?)\b|trusted execution|confidential computing',
'GPU':r'\bgpus?\b','侧信道':r'side ?channels?','微架构':r'microarchitect','IoT':r'\biots?\b|internet of things','固件':r'firmware',
'自动驾驶':r'autonomous (?:driving|vehicles?)|self driving','Android':r'\bandroid\b','浏览器':r'browser','Web':r'\bweb\b|website','DNS':r'\bdns(?:sec)?\b','TLS':r'\b(?:d?tls|https)\b',
'5G':r'\b5g\b','钓鱼':r'phishing','恶意软件':r'malware|ransomware','Passkey':r'passkeys?|\bfido2?\b|webauthn','认证':r'\bauthentication\b',
'差分隐私':r'differential(?:ly)? priva|\bldp\b','零知识':r'zero knowledge|\bzk\w*|snarks?','同态加密':r'homomorphic|\bt?fhe\b|ckks','多方计算':r'\bmpc\b|multi ?party (?:secure )?computation',
'后量子':r'post ?quantum|\bpqc\b|ml kem|ml dsa','隐私检索':r'\bpir\b|private information retrieval','区块链':r'blockchain|bitcoin|ethereum','智能合约':r'smart contracts?',
'SoK':r'\bsok\b|systematization of knowledge','实证研究':r'empirical|measurement|in the wild','用户研究':r'user stud|interview|qualitative|mixed methods','形式化验证':r'formal(?:ly)? (?:analys|verif)|model checking'}
areas={
'供应链与依赖':r'supply chain|\bsboms?\b|software bill|open source (?:software|project|package)|pypi|\bnpm\b|software (?:sign|update)|malicious packages?|package registr|(?:package|software|library|project) dependencies|third party librar|github actions|sigstore|model (?:lineage|provenance)|provenance of .*models?',
'区块链与共识':r'nakamoto|blockchain|bitcoin|ethereum|cryptocurrenc|smart contracts?|web3|\b(?:defi|nft|bft|evm|dapp|mev|dex)s?\b|cross chain|mempool|byzantine|consensus|on chain|rollup|stablecoin|decentralized (?:finance|exchange)|lightning network|crypto (?:assets?|exchanges?|wallets?)|solidity',
'密码与安全计算':r'cryptograph|cryptosystem|\b(?:dsse|apake|hashing|ballot|voting)\b|verifiable quantum computation|group messaging|encrypt|cipher|signature|snark|homomorph|\b(?:zk\w*|mpc|t?fhe|aes|psi|pqc|pir|oram|ecdsa|rsa|vole|ckks|kem|ml kem|ml dsa|prf|dpf|pake|oprf|2pc|ot)\b|zero knowledge|two party|multi ?party|key (?:exchange|agreement|encapsulation|generation|distribution)|private (?:set|retrieval|information|aggregation|join|intersection|search)|post ?quantum|lattice|secret shar|oblivious|garbled|secure (?:aggregation|inference|computation|transformer)|anonymous credential|commitment|secure .*inference|functional secret|message franking|verifiable (?:computation|shuffle)|randomness beacon|threshold (?:sign|crypt)|hash function|private .*inference',
'硬件与机密计算':r'\b(?:arm|cpu|gpu|fpga|tee|sgx|sev|tdx|dram|sram|ssd|risc v|intel|amd|nvidia|tlb|asic|rtl|soc|dram|cca|isa|cvm|mte)s?\b|microarchitect|side ?channel|rowhammer|trustzone|enclave|hardware|processor|cache (?:timing|attack|side)|spectre|speculative execution|trusted execution|confidential (?:comput|vm|virtual)|chiplet|power analysis|memory tagging|fault injection|timing attack|electromagnetic|transient execution|silicon',
'物联网与物理系统':r'\b(?:iot|cps|ics|uav|vr|xr|plc|ar|iiot|gps|gnss)s?\b|robot|vehicle|automotive|autonomous driving|self driving|drone|firmware|embedded|sensor|lidar|radar|cyber ?physical|industrial|\bmcu\b|smart (?:home|grid|speaker)|control systems?|camera|satellite|physical world|wearable|virtual reality|unmanned|aerial|augmented reality|voice assistant|charging|aviation|3d printing|connected car|medical device',
'大模型与智能体':r'\bm?llms?\b|large (?:\w+ )?language model|language models?|\bagent(?:ic|s)?\b|\b(?:mcp|rag|graphrag|vlms?|genai|aigc)\b|(?:chat)?gpt|retrieval augmented|prompt|jailbreak|generative ai|foundation model|vision language|chatbot|ai assistant|transformer|guardrail',
'软件与程序分析':r'fuzz|correctness proofs?|formal(?:ly)? (?:analys|verif)|sanitizer|decompil|disassembl|program analysis|program verification|static analysis|dynamic analysis|taint|symbolic execution|concolic|\bbugs?\b|compil|\bbinar(?:y|ies)\b|patch(?:ing|es)?\b|code (?:analysis|coverage|reuse|generation|review)|\brust\b|obfuscat|reverse engineering|webassembly|source code|out of bounds|type confusion|use after free|memory safety|software (?:testing|security)|api misuse|programming language|program synthesis|control flow|debugging|data flow|root cause',
'机器学习与内容安全':r'\b(?:ai|ml|gnn|cnn|dnn|dl|nlp|clip|lora|vae|fl|gan|vit)s?\b|neural|machine learning|deep learning|training data|deep ?fake|poisoning (?!.*(?:dns|cache))|backdoor|unlearn|federated|split learning|nearest neighbors|robustness certification|adversarial observations|tabular data synthesis|inference attack|model (?:inversion|extraction|ownership|stealing|compression|training)|generative model|diffusion|text to (?:image|video)|generated (?:text|image|content)|adversarial (?:attack|patch|example|robust|perturb|defen|train)|classifier|multi ?modal|reinforcement learning|watermark|fine tun|pre ?train|image generation|training (?:set|graph)|large vision|speech recognition|membership inference|gradient (?:inver|leak)|facial recognition|face recognition|object detection|model stealing|model merging|adversarially|language modeling',
'系统与云安全':r'kernel|linux|windows\b|macos|memory|container|hypervisor|virtuali[sz]|virtual machine|file system|filesystem|sandbox|kubernetes|serverless|cloud|operating system|isolation|privileg|trusted platform|access control|process isolation|compartment|data race|\b(?:os|ipc|vm|vms|ebpf|aslr|kvm)\b|driver|storage|race condition|concurrency|concurrent system|bootloader|runtime|multi tenant|distributed system|microservice',
'Web 与移动平台':r'android|\bios\b|browser|javascript|website|webpage|\bweb\b|webview|cross site|cross origin|http|\burl|mobile app|smartphone|mini ?app|mini program|cookie|extension|app store|\bapps?\b|\bxss\b|html|\bdom\b|websocket|chrome\b|wordpress|mobile (?:device|malware)|fingerprinting|php\b',
'网络与通信':r'\b(?:dns\w*|d?tls|tcp|udp|quic|bgp|rpki|5g|4g|lte|ran|vpn|ip|ipv[46]|tor|ble|wi ?fi|ddos|dos|nat|smtp|rfid|ssh|cdn|p2p|webrtc|lan|sdn|isp|aspa|nfc|lora)\b|(?<!neural )network|traffic|wireless|bluetooth|cellular|censorship|domain name|routing|internet|packet|proxy|tunnel|broadband|baseband|denial of service|jammin|telecom|communication|certificate|middlebox|protocol|radio|ethernet|covert channel',
'身份与认证':r'authenticat|biometric|password|passkey|\blog ?in\b|single sign|sign in|oauth|identity|account recover|credential|captcha|honey vault|fido|2fa|multi factor|authorization|webauthn|sso\b|face verification|iris|fingerprint recognition',
'威胁检测与网络犯罪':r'malware|ransomware|spam|scam|phishing|fraud|criminal|cybercrime|abuse|botnet|intrusion|provenance|\bapt\b|advanced persistent threat|threat intelligence|cyber threat|threat detection|dark web|underground|threat hunt|forensic|social engineering|malicious|anomaly detection|attack detection|misinformation|disinformation|money laundering|abusive|security operations|stolen data|incident response|security alert',
'隐私与数据保护':r'privac|private|anonym|tracking|tracker|data protection|data leak|gdpr|data breach|deanonym|location|profiling|inference|data shar|data minim|re identification|confidential|censor|data usage|personal (?:data|information)|sensitive (?:data|information)|data retention|data release|leakage|eavesdrop|\bldp\b',
'人因与安全治理':r'\buser[s ]|usable|usability|interview|perception|survey|experience|awareness|practice|qualitative|mixed method|human|children|participants?|developer|victim|survivor|social media|online safety|community|policy|policies|regulation|compliance|risk assessment|security advice|organization|people|consent|decision|vulnerability disclosure|cybersecurity|education|ethical|governance|practitioner|culture|trust in|adoption|consumer|warning|workplace|online harm|digital safety|perspective[s ]|responsible disclosure',
'软件漏洞与防护':r'vulnerab|exploit|\bbug\b|vuln|software|code|library|testing|program |\bapi\b|security fix|parsing|injection|execution|debug|compromise|scripting|arbitrary read|reversing'}
rules=lambda rules:{k:re.compile(v) for k,v in rules.items()}
if __name__=='__main__':
    base='work/records.csv' if '--fresh' in sys.argv else 'data/papers_full.csv'
    rows=read(base)
    sources=read('data/full_sources.csv')
    a,t=rules(areas),rules(terms)
    for r in rows:
        title=normal(r['title'])
        groups=[k for k,v in a.items() if v.search(title)]
        tags=[k for k,v in t.items() if v.search(title)]
        r.update(primary=groups[0] if groups else '其他或待判断',related=' | '.join(groups[1:]),keywords=' | '.join(tags))
    assert len({r['title'].casefold() for r in rows})==len(rows)==sum(int(s['count']) for s in sources)
    assert all(r['authors'] and r['link'].startswith('https://') for r in rows)
    for s in sources:assert int(s['count'])==sum(r['source']==s['source'] for r in rows)
    print(Counter(r['primary'] for r in rows))
    for k in terms:
        print(k,*[sum(k in r['keywords'].split(' | ') for r in rows if r['year']==y) for y in ['2025','2026']])
    write('data/papers_full.csv',rows)
    Path('data/topic_rules.json').write_text(json.dumps(dict(primary=areas,terms=terms),ensure_ascii=False,indent=2),encoding='utf8')
    src=dict(label='四大安全会议官方目录',files=['data/papers_full.csv','data/topic_rules.json'],coverage=dict(startDate='2025-01-01',endDate='2026-12-31'),caveats=['按举办年份归组。前三会使用录用名单，USENIX 按论文集。主方向用标题规则首个匹配，专题允许重叠。'],
        metricDefinitions=[dict(label='论文数',definition='每条题录计一次，同一专题每篇最多命中一次。'),dict(label='年度占比',definition='该主题当年命中数除以筛选范围内该年题录总数。')],
        evidenceFlow=[dict(title=s['conference']+' '+s['year']+' · '+s['count']+' 篇',detail='GET '+s['source']) for s in sources])
    q=dict(rows=rows,source=src,methods=[dict(language='text',code='python scripts/fetch_lists.py\npython scripts/extract_lists.py\npython scripts/build_full.py --fresh\n按官网原序解析标题和作者。排除 Enigma 和获奖讨论。标题转小写，连字符转空格，按 topic_rules.json 顺序匹配主方向及独立专题。')])
    snapshot=dict(title='四大安全顶会研究地图',surface='dashboard',generatedAt=max(s['accessed_utc'] for s in sources),filters=[],queries={'papers':q,'catalog':dict(rows=sources,source=src,methods=q['methods'])})
    Path('work').mkdir(exist_ok=True)
    Path('work/full.json').write_text(json.dumps(snapshot,ensure_ascii=False),encoding='utf8')
