#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from moveit_msgs.msg import PlanningScene, CollisionObject
from moveit_msgs.srv import ApplyPlanningScene
from shape_msgs.msg import SolidPrimitive
from geometry_msgs.msg import Pose
import sys
import xml.etree.ElementTree as ET
import math
import time

class WorldPublisher(Node):
    def __init__(self, world_file, service_name, offset_x=0.0, offset_y=0.0, offset_z=0.0):
        super().__init__('world_publisher')
        self.service_name = service_name
        self.offset = (offset_x, offset_y, offset_z)
        # Создаём клиент для сервиса apply_planning_scene
        self.cli = self.create_client(ApplyPlanningScene, service_name)
        self.load_and_publish(world_file)

    def parse_pose(self, pose_str):
        parts = list(map(float, pose_str.strip().split()))
        if len(parts) != 6:
            return (0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 1.0)
        x, y, z, roll, pitch, yaw = parts
        qx = math.sin(roll/2) * math.cos(pitch/2) * math.cos(yaw/2) - math.cos(roll/2) * math.sin(pitch/2) * math.sin(yaw/2)
        qy = math.cos(roll/2) * math.sin(pitch/2) * math.cos(yaw/2) + math.sin(roll/2) * math.cos(pitch/2) * math.sin(yaw/2)
        qz = math.cos(roll/2) * math.cos(pitch/2) * math.sin(yaw/2) - math.sin(roll/2) * math.sin(pitch/2) * math.cos(yaw/2)
        qw = math.cos(roll/2) * math.cos(pitch/2) * math.cos(yaw/2) + math.sin(roll/2) * math.sin(pitch/2) * math.sin(yaw/2)
        return (x, y, z), (qx, qy, qz, qw)

    def parse_world_file(self, filename):
        tree = ET.parse(filename)
        root = tree.getroot()
        objects = []
        
        for model in root.findall('.//model'):
            name = model.get('name')
            self.get_logger().info(f'Found model: {name}')
            
            # Проверяем static
            static_elem = model.find('static')
            if static_elem is None or static_elem.text != 'true':
                self.get_logger().info(f'Skipping {name} (not static)')
                continue
                
            # Пропускаем солнце (не объект коллизии)
            if name == 'sun':
                continue
            
            # Получаем позицию
            pose_elem = model.find('pose')
            if pose_elem is None:
                # Для ground_plane может не быть pose, используем (0,0,0)
                if name == 'ground_plane':
                    pos = (0.0, 0.0,0.0)
                    quat = (0.0, 0.0, 0.0, 1.0)
                else:
                    self.get_logger().warning(f'No pose for {name}')
                    continue
            else:
                pos, quat = self.parse_pose(pose_elem.text)
            
            # Применяем смещение
            x = pos[0] + self.offset[0]
            y = pos[1] + self.offset[1]
            z = pos[2] + self.offset[2]
            
            # Ищем collision
            collision = model.find('.//collision')
            if collision is None:
                self.get_logger().warning(f'No collision for {name}')
                continue
                
            # Ищем геометрию
            geom = collision.find('.//geometry')
            if geom is None:
                self.get_logger().warning(f'No geometry for {name}')
                continue
                
            # Определяем тип геометрии
            box = geom.find('box')
            cylinder = geom.find('cylinder')
            sphere = geom.find('sphere')
            
            shape_type = None
            params = []
            
            if box is not None:
                size_elem = box.find('size')
                if size_elem is not None:
                    size = list(map(float, size_elem.text.split()))
                    shape_type = 'box'
                    params = size
                else:
                    self.get_logger().warning(f'No size for box in {name}')
                    continue
            elif cylinder is not None:
                radius_elem = cylinder.find('radius')
                length_elem = cylinder.find('length')
                if radius_elem is not None and length_elem is not None:
                    radius = float(radius_elem.text)
                    length = float(length_elem.text)
                    shape_type = 'cylinder'
                    params = [length,radius]
                else:
                    self.get_logger().warning(f'Missing radius or length for cylinder in {name}')
                    continue
            elif sphere is not None:
                radius_elem = sphere.find('radius')
                if radius_elem is not None:
                    radius = float(radius_elem.text)
                    shape_type = 'sphere'
                    params = [radius]
                else:
                    self.get_logger().warning(f'No radius for sphere in {name}')
                    continue
            else:
                self.get_logger().warning(f'Unsupported geometry type in {name}')
                continue
            
            # Для ground_plane используем размеры из файла (они уже правильные)
            local_pos = (0.0, 0.0, 0.0)
            local_quat = (0.0, 0.0, 0.0, 1.0)
            
            objects.append({
                'name': name,
                'pose_pos': (x, y, z),
                'pose_quat': quat,
                'shapes': [{
                    'type': shape_type,
                    'params': params,
                    'local_pos': local_pos,
                    'local_quat': local_quat
                }]
            })
            
            self.get_logger().info(f'Added {name} with shape {shape_type}, params: {params}')
        
        return objects

    def build_scene_message(self, objects):
        scene = PlanningScene()
        scene.is_diff = True
        scene.world.collision_objects = []
        
        for obj in objects:
            co = CollisionObject()
            co.id = obj['name']
            co.header.frame_id = 'world'
            co.operation = CollisionObject.ADD
            
            # Устанавливаем позу объекта
            pose = Pose()
            pose.position.x = obj['pose_pos'][0]
            pose.position.y = obj['pose_pos'][1]
            pose.position.z = obj['pose_pos'][2]
            pose.orientation.x = obj['pose_quat'][0]
            pose.orientation.y = obj['pose_quat'][1]
            pose.orientation.z = obj['pose_quat'][2]
            pose.orientation.w = obj['pose_quat'][3]
            co.pose = pose
            
            # Добавляем примитивы
            for shape in obj['shapes']:
                primitive = SolidPrimitive()
                if shape['type'] == 'box':
                    primitive.type = SolidPrimitive.BOX
                    primitive.dimensions = shape['params']
                elif shape['type'] == 'cylinder':
                    primitive.type = SolidPrimitive.CYLINDER
                    primitive.dimensions = shape['params']  # [radius, height]
                elif shape['type'] == 'sphere':
                    primitive.type = SolidPrimitive.SPHERE
                    primitive.dimensions = shape['params']
                else:
                    continue
                
                local_pose = Pose()
                local_pose.position.x = shape['local_pos'][0]
                local_pose.position.y = shape['local_pos'][1]
                local_pose.position.z = shape['local_pos'][2]
                local_pose.orientation.x = shape['local_quat'][0]
                local_pose.orientation.y = shape['local_quat'][1]
                local_pose.orientation.z = shape['local_quat'][2]
                local_pose.orientation.w = shape['local_quat'][3]
                
                co.primitives.append(primitive)
                co.primitive_poses.append(local_pose)
            
            scene.world.collision_objects.append(co)
        
        return scene

    def load_and_publish(self, filename):
        objects = self.parse_world_file(filename)
        if not objects:
            self.get_logger().error('No objects found in world file.')
            return

        scene_msg = self.build_scene_message(objects)

        # Ждём, пока сервис станет доступен
        if not self.cli.wait_for_service(timeout_sec=5.0):
            self.get_logger().error(f'Service {self.service_name} not available!')
            return

        # Создаём запрос
        req = ApplyPlanningScene.Request()
        req.scene = scene_msg

        # Вызываем сервис синхронно
        self.get_logger().info(f'Calling service {self.service_name}...')
        future = self.cli.call_async(req)
        rclpy.spin_until_future_complete(self, future, timeout_sec=2.0)

        if future.result() is not None:
            self.get_logger().info(f'Scene applied via service with {len(scene_msg.world.collision_objects)} objects')
        else:
            self.get_logger().error('Service call failed')

def main():
    rclpy.init()
    if len(sys.argv) < 3:
        print('Usage: world_parser.py <world_file> <service_name> [offset_x] [offset_y] [offset_z]')
        print('Example: world_parser.py /path/to/world.world /r1/apply_planning_scene 0.0 0.0 0.0')
        return
    world_file = sys.argv[1]
    service_name = sys.argv[2]
    offset_x = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    offset_y = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
    offset_z = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0

    node = WorldPublisher(world_file, service_name, offset_x, offset_y, offset_z)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()