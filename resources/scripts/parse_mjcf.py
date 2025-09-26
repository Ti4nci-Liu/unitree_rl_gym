import xml.etree.ElementTree as ET
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.style import Style
from typing import List, Dict

# 初始化 rich console
console = Console()

def format_range(raw_range: str) -> str:
    """格式化range字符串，确保数字对齐"""
    if raw_range == 'None':
        return "[     None     ]"
    
    try:
        # 分割两个数字
        nums = raw_range.split()
        if len(nums) != 2:
            return f"[ {raw_range:^13} ]"
        
        # 统一格式化为6字符宽度（包含小数点）
        num1 = f"{float(nums[0]):6.4f}".replace("nan", " None")
        num2 = f"{float(nums[1]):6.4f}".replace("nan", "None ")
        
        # 处理特殊情况（如负数和小数点对齐）
        num1 = num1[:6].rjust(6)
        num2 = num2[:6].ljust(6)
        
        return f"[{num1}, {num2}]"
    except:
        return f"[ {raw_range:^13} ]"

def parse_mjcf(file_path: str) -> List[Dict]:
    """解析MJCF文件，提取body和joint信息"""
    try:
        tree = ET.parse(file_path)
        root = tree.getroot()
    except Exception as e:
        console.print(f"[bold red]Error parsing MJCF file: {e}[/]")
        return []
    
    bodies_info = []
    worldbody = root.find('worldbody')
    if worldbody is None:
        console.print("[bold yellow]No worldbody found in MJCF file[/]")
        return bodies_info
    
    def process_body(body_element, parent_name='world'):
        body_name = body_element.get('name', f'unnamed_{parent_name}_child')
        body_info = {
            'body_name': body_name,
            'joints': []
        }
        
        for joint in body_element.findall('joint'):
            joint_info = {
                'name': joint.get('name', f'unnamed_joint_in_{body_name}'),
                'type': joint.get('type', 'hinge'),
                'axis': joint.get('axis', '0 0 1'),
                'range': format_range(joint.get('range', 'None')),
            }
            body_info['joints'].append(joint_info)
        
        bodies_info.append(body_info)
        for child_body in body_element.findall('body'):
            process_body(child_body, body_name)
    
    for body in worldbody.findall('body'):
        process_body(body)
    
    return bodies_info

def display_body_joint_info(bodies_info: List[Dict]):
    """使用rich库显示美化后的信息"""
    if not bodies_info:
        console.print("[bold yellow]No body information found in MJCF file[/]")
        return
    
    # Body表格
    body_table = Table(
        title="[bold cyan]MJCF Body List[/]",
        title_style=Style(color="cyan", bold=True),
        border_style="bright_blue",
        show_header=True,
        header_style="bold magenta",
        width=40
    )
    body_table.add_column("No.", style="bright_white", justify="right", width=5)
    body_table.add_column("Body Name", style="green", justify="left")
    
    for idx, body in enumerate(bodies_info, 0):
        body_table.add_row(f"[bold]{idx}[/]", f"[bold]{body['body_name']}[/]")
    
    console.print(body_table)
    
    # Joint表格
    all_joints = [j for body in bodies_info for j in body['joints']]
    if not all_joints:
        console.print("[bold yellow]No joint information found in MJCF file[/]")
        return
    
    joint_table = Table(
        title="[bold cyan]MJCF Joint Properties[/]",
        title_style=Style(color="cyan", bold=True),
        border_style="bright_green",
        show_header=True,
        header_style="bold bright_cyan",
        width=90
    )
    
    joint_table.add_column("No.", style="bright_white", justify="right", width=5)
    joint_table.add_column("Joint Name", style="bright_yellow", width=30)
    joint_table.add_column("Type", style="cyan", width=10)
    joint_table.add_column("Axis", style="bright_blue", width=12)
    joint_table.add_column("Range", style="bright_red", width=25)  # 加宽以适应格式
    
    for idx, joint in enumerate(all_joints, 1):
        joint_table.add_row(
            f"[bold]{idx}[/]",
            joint['name'],
            joint['type'],
            joint['axis'],
            f"[bright_red]{joint['range']}[/]"
        )
    
    console.print("\n")
    console.print(joint_table)

if __name__ == "__main__":
    console.print(Panel(
        "[bold cyan]MJCF Parser[/] - Extract body and joint information",
        border_style="cyan",
        padding=(1, 2),
        width=60
    ))
    
    mjcf_file = 'resources/robots/g1_description/g1_23dof.xml'
    bodies_info = parse_mjcf(mjcf_file)
    
    if bodies_info:
        display_body_joint_info(bodies_info)
    else:
        console.print("[bold yellow]No body information found in MJCF file[/]")